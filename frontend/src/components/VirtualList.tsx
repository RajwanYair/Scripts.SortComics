import React, { useRef, useState, useEffect, useCallback, useMemo } from 'react'

interface VirtualListProps<T> {
  items: T[]
  itemHeight: number | ((item: T, index: number) => number)
  renderItem: (item: T, index: number, style: React.CSSProperties) => React.ReactNode
  overscan?: number
  className?: string
  onEndReached?: () => void
  endReachedThreshold?: number
  emptyMessage?: string
  loading?: boolean
  loadingMessage?: string
}

interface VirtualListState {
  scrollTop: number
  containerHeight: number
}

/**
 * High-performance virtual scrolling list component
 * Only renders items that are visible in the viewport
 */
export function VirtualList<T>({
  items,
  itemHeight,
  renderItem,
  overscan = 3,
  className = '',
  onEndReached,
  endReachedThreshold = 200,
  emptyMessage = 'No items to display',
  loading = false,
  loadingMessage = 'Loading...'
}: VirtualListProps<T>) {
  const containerRef = useRef<HTMLDivElement>(null)
  const [state, setState] = useState<VirtualListState>({
    scrollTop: 0,
    containerHeight: 0
  })

  // Calculate heights
  const getItemHeight = useCallback((index: number): number => {
    if (typeof itemHeight === 'function') {
      return itemHeight(items[index], index)
    }
    return itemHeight
  }, [items, itemHeight])

  // Calculate total height and item positions
  const { totalHeight, itemPositions } = useMemo(() => {
    const positions: number[] = []
    let totalHeight = 0

    for (let i = 0; i < items.length; i++) {
      positions.push(totalHeight)
      totalHeight += getItemHeight(i)
    }

    return { totalHeight, itemPositions: positions }
  }, [items, getItemHeight])

  // Calculate visible range
  const { startIndex, endIndex } = useMemo(() => {
    const { scrollTop, containerHeight } = state

    if (items.length === 0) {
      return { startIndex: 0, endIndex: 0 }
    }

    // Binary search for start index
    let start = 0
    let end = items.length - 1

    while (start < end) {
      const mid = Math.floor((start + end) / 2)
      if (itemPositions[mid] + getItemHeight(mid) < scrollTop) {
        start = mid + 1
      } else {
        end = mid
      }
    }

    const startIndex = Math.max(0, start - overscan)

    // Find end index
    let endIdx = startIndex
    let accumulatedHeight = itemPositions[startIndex]

    while (endIdx < items.length && accumulatedHeight < scrollTop + containerHeight) {
      accumulatedHeight += getItemHeight(endIdx)
      endIdx++
    }

    const endIndex = Math.min(items.length, endIdx + overscan)

    return { startIndex, endIndex }
  }, [state, items, itemPositions, getItemHeight, overscan])

  // Handle scroll
  const handleScroll = useCallback((e: React.UIEvent<HTMLDivElement>) => {
    const container = e.currentTarget
    const { scrollTop, scrollHeight, clientHeight } = container

    setState(prev => ({
      ...prev,
      scrollTop
    }))

    // Check if near end for infinite scroll
    if (onEndReached && scrollHeight - scrollTop - clientHeight < endReachedThreshold) {
      onEndReached()
    }
  }, [onEndReached, endReachedThreshold])

  // Update container height on resize
  useEffect(() => {
    const container = containerRef.current
    if (!container) return

    const updateHeight = () => {
      setState(prev => ({
        ...prev,
        containerHeight: container.clientHeight
      }))
    }

    updateHeight()

    const resizeObserver = new ResizeObserver(updateHeight)
    resizeObserver.observe(container)

    return () => resizeObserver.disconnect()
  }, [])

  // Render visible items
  const visibleItems = useMemo(() => {
    const result: React.ReactNode[] = []

    for (let i = startIndex; i < endIndex; i++) {
      const style: React.CSSProperties = {
        position: 'absolute',
        top: itemPositions[i],
        left: 0,
        right: 0,
        height: getItemHeight(i)
      }

      result.push(renderItem(items[i], i, style))
    }

    return result
  }, [startIndex, endIndex, items, itemPositions, getItemHeight, renderItem])

  if (items.length === 0 && !loading) {
    return (
      <div className={`flex items-center justify-center p-8 text-gray-500 dark:text-gray-400 ${className}`}>
        {emptyMessage}
      </div>
    )
  }

  return (
    <div
      ref={containerRef}
      className={`overflow-auto ${className}`}
      onScroll={handleScroll}
    >
      <div
        style={{
          height: totalHeight,
          position: 'relative',
          width: '100%'
        }}
      >
        {visibleItems}
      </div>
      {loading && (
        <div className="text-center py-4 text-gray-500 dark:text-gray-400">
          {loadingMessage}
        </div>
      )}
    </div>
  )
}

/**
 * Simple virtual list for fixed-height items
 */
interface SimpleVirtualListProps<T> {
  items: T[]
  itemHeight: number
  renderItem: (item: T, index: number) => React.ReactNode
  className?: string
}

export function SimpleVirtualList<T>({
  items,
  itemHeight,
  renderItem,
  className = ''
}: SimpleVirtualListProps<T>) {
  return (
    <VirtualList
      items={items}
      itemHeight={itemHeight}
      className={className}
      renderItem={(item, index, style) => (
        <div key={index} style={style}>
          {renderItem(item, index)}
        </div>
      )}
    />
  )
}

/**
 * Hook for virtual list calculations
 */
export function useVirtualList<T>(
  items: T[],
  itemHeight: number,
  containerHeight: number
) {
  const [scrollTop, setScrollTop] = useState(0)

  const visibleCount = Math.ceil(containerHeight / itemHeight) + 2
  const startIndex = Math.max(0, Math.floor(scrollTop / itemHeight) - 1)
  const endIndex = Math.min(items.length, startIndex + visibleCount)
  const offsetY = startIndex * itemHeight
  const totalHeight = items.length * itemHeight

  const visibleItems = items.slice(startIndex, endIndex)

  return {
    visibleItems,
    startIndex,
    endIndex,
    offsetY,
    totalHeight,
    setScrollTop
  }
}

/**
 * Virtualized grid for items of equal size
 */
interface VirtualGridProps<T> {
  items: T[]
  itemWidth: number
  itemHeight: number
  renderItem: (item: T, index: number) => React.ReactNode
  className?: string
  gap?: number
}

export function VirtualGrid<T>({
  items,
  itemWidth,
  itemHeight,
  renderItem,
  className = '',
  gap = 8
}: VirtualGridProps<T>) {
  const containerRef = useRef<HTMLDivElement>(null)
  const [state, setState] = useState({ scrollTop: 0, containerWidth: 0, containerHeight: 0 })

  useEffect(() => {
    const container = containerRef.current
    if (!container) return

    const updateSize = () => {
      setState(prev => ({
        ...prev,
        containerWidth: container.clientWidth,
        containerHeight: container.clientHeight
      }))
    }

    updateSize()

    const resizeObserver = new ResizeObserver(updateSize)
    resizeObserver.observe(container)

    return () => resizeObserver.disconnect()
  }, [])

  const columns = Math.max(1, Math.floor((state.containerWidth + gap) / (itemWidth + gap)))
  const rows = Math.ceil(items.length / columns)
  const totalHeight = rows * (itemHeight + gap) - gap

  const visibleStartRow = Math.max(0, Math.floor(state.scrollTop / (itemHeight + gap)) - 1)
  const visibleEndRow = Math.min(rows, Math.ceil((state.scrollTop + state.containerHeight) / (itemHeight + gap)) + 1)

  const handleScroll = (e: React.UIEvent<HTMLDivElement>) => {
    setState(prev => ({ ...prev, scrollTop: e.currentTarget.scrollTop }))
  }

  const visibleItems: React.ReactNode[] = []

  for (let row = visibleStartRow; row < visibleEndRow; row++) {
    for (let col = 0; col < columns; col++) {
      const index = row * columns + col
      if (index >= items.length) break

      const style: React.CSSProperties = {
        position: 'absolute',
        top: row * (itemHeight + gap),
        left: col * (itemWidth + gap),
        width: itemWidth,
        height: itemHeight
      }

      visibleItems.push(
        <div key={index} style={style}>
          {renderItem(items[index], index)}
        </div>
      )
    }
  }

  return (
    <div
      ref={containerRef}
      className={`overflow-auto ${className}`}
      onScroll={handleScroll}
    >
      <div style={{ height: totalHeight, position: 'relative', width: '100%' }}>
        {visibleItems}
      </div>
    </div>
  )
}
