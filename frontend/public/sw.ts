/// <reference lib="webworker" />

const CACHE_NAME = 'comic-sorter-v2.1.1'
const RUNTIME_CACHE = 'comic-sorter-runtime'

// Assets to cache on install
const PRECACHE_ASSETS = [
  '/',
  '/index.html',
  '/manifest.json'
]

// API endpoints that should NOT be cached
const API_PATTERNS = [
  /^\/api\//,
  /^http:\/\/localhost:8000/
]

// Cache strategies
type CacheStrategy = 'cache-first' | 'network-first' | 'stale-while-revalidate'

function getCacheStrategy(url: string): CacheStrategy {
  // HTML documents - network first
  if (url.endsWith('.html') || url === '/') {
    return 'network-first'
  }
  
  // Static assets (JS, CSS, images) - cache first
  if (/\.(js|css|png|jpg|jpeg|gif|svg|ico|woff2?)$/.test(url)) {
    return 'cache-first'
  }
  
  // Default to stale-while-revalidate
  return 'stale-while-revalidate'
}

// Type assertion for service worker
declare const self: ServiceWorkerGlobalScope

// Install event - precache assets
self.addEventListener('install', (event: ExtendableEvent) => {
  event.waitUntil(
    caches.open(CACHE_NAME)
      .then(cache => cache.addAll(PRECACHE_ASSETS))
      .then(() => self.skipWaiting())
  )
})

// Activate event - clean up old caches
self.addEventListener('activate', (event: ExtendableEvent) => {
  event.waitUntil(
    caches.keys()
      .then(cacheNames => {
        return Promise.all(
          cacheNames
            .filter(name => name !== CACHE_NAME && name !== RUNTIME_CACHE)
            .map(name => caches.delete(name))
        )
      })
      .then(() => self.clients.claim())
  )
})

// Fetch event - apply caching strategies
self.addEventListener('fetch', (event: FetchEvent) => {
  const { request } = event
  const url = new URL(request.url)
  
  // Skip non-GET requests
  if (request.method !== 'GET') return
  
  // Skip API requests - always network
  if (API_PATTERNS.some(pattern => pattern.test(url.pathname) || pattern.test(request.url))) {
    return
  }
  
  // Skip WebSocket connections
  if (url.protocol === 'ws:' || url.protocol === 'wss:') {
    return
  }
  
  const strategy = getCacheStrategy(url.pathname)
  
  switch (strategy) {
    case 'cache-first':
      event.respondWith(cacheFirst(request))
      break
    case 'network-first':
      event.respondWith(networkFirst(request))
      break
    case 'stale-while-revalidate':
      event.respondWith(staleWhileRevalidate(request))
      break
  }
})

// Cache-first strategy
async function cacheFirst(request: Request): Promise<Response> {
  const cached = await caches.match(request)
  if (cached) return cached
  
  try {
    const response = await fetch(request)
    if (response.ok) {
      const cache = await caches.open(RUNTIME_CACHE)
      cache.put(request, response.clone())
    }
    return response
  } catch {
    return new Response('Offline', { status: 503, statusText: 'Service Unavailable' })
  }
}

// Network-first strategy
async function networkFirst(request: Request): Promise<Response> {
  try {
    const response = await fetch(request)
    if (response.ok) {
      const cache = await caches.open(RUNTIME_CACHE)
      cache.put(request, response.clone())
    }
    return response
  } catch {
    const cached = await caches.match(request)
    if (cached) return cached
    return new Response('Offline', { status: 503, statusText: 'Service Unavailable' })
  }
}

// Stale-while-revalidate strategy
async function staleWhileRevalidate(request: Request): Promise<Response> {
  const cache = await caches.open(RUNTIME_CACHE)
  const cached = await cache.match(request)
  
  const fetchPromise = fetch(request).then(response => {
    if (response.ok) {
      cache.put(request, response.clone())
    }
    return response
  }).catch(() => null)
  
  return cached || (await fetchPromise) || new Response('Offline', { status: 503 })
}

// Handle messages from the main thread
self.addEventListener('message', (event: ExtendableMessageEvent) => {
  if (event.data?.type === 'SKIP_WAITING') {
    self.skipWaiting()
  }
  
  if (event.data?.type === 'CLEAR_CACHE') {
    event.waitUntil(
      caches.keys().then(names => Promise.all(names.map(name => caches.delete(name))))
    )
  }
})

// Background sync for offline operations (when available)
self.addEventListener('sync', (event: SyncEvent) => {
  if (event.tag === 'background-sync') {
    event.waitUntil(doBackgroundSync())
  }
})

async function doBackgroundSync() {
  // Placeholder for background sync logic
  // Could sync pending operations when back online
  console.log('[SW] Background sync triggered')
}

// Push notifications (when available)
self.addEventListener('push', (event: PushEvent) => {
  const data = event.data?.json() ?? { title: 'Comic Sorter', body: 'New notification' }
  
  event.waitUntil(
    self.registration.showNotification(data.title, {
      body: data.body,
      icon: '/icons/icon-192x192.png',
      badge: '/icons/icon-72x72.png',
      tag: 'comic-sorter-notification'
    })
  )
})

self.addEventListener('notificationclick', (event: NotificationEvent) => {
  event.notification.close()
  event.waitUntil(
    self.clients.openWindow('/')
  )
})

export {}
