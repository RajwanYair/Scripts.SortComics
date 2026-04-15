import React, { useMemo } from 'react'

interface ChartData {
  label: string
  value: number
  color?: string
}

interface BarChartProps {
  data: ChartData[]
  title?: string
  maxValue?: number
  height?: number
  showValues?: boolean
  horizontal?: boolean
  className?: string
}

interface PieChartProps {
  data: ChartData[]
  title?: string
  size?: number
  donut?: boolean
  showLegend?: boolean
  className?: string
}

interface LineChartProps {
  data: ChartData[]
  title?: string
  height?: number
  showDots?: boolean
  showArea?: boolean
  color?: string
  className?: string
}

// Default color palette
const COLORS = [
  '#0ea5e9', // primary
  '#22c55e', // green
  '#f59e0b', // amber
  '#ef4444', // red
  '#8b5cf6', // purple
  '#ec4899', // pink
  '#14b8a6', // teal
  '#f97316', // orange
]

export function BarChart({
  data,
  title,
  maxValue,
  height = 200,
  showValues = true,
  horizontal = false,
  className = ''
}: BarChartProps) {
  const max = maxValue || Math.max(...data.map(d => d.value))
  
  return (
    <div className={`bg-white dark:bg-gray-800 rounded-lg p-4 ${className}`}>
      {title && <h3 className="text-sm font-medium text-gray-700 dark:text-gray-200 mb-4">{title}</h3>}
      
      {horizontal ? (
        <div className="space-y-3">
          {data.map((item, i) => (
            <div key={i} className="flex items-center gap-3">
              <span className="text-xs text-gray-500 dark:text-gray-400 w-20 truncate">{item.label}</span>
              <div className="flex-1 h-6 bg-gray-100 dark:bg-gray-700 rounded-full overflow-hidden">
                <div
                  className="h-full rounded-full transition-all duration-500"
                  style={{
                    width: `${(item.value / max) * 100}%`,
                    backgroundColor: item.color || COLORS[i % COLORS.length]
                  }}
                />
              </div>
              {showValues && (
                <span className="text-xs font-medium text-gray-700 dark:text-gray-200 w-12 text-right">
                  {item.value.toLocaleString()}
                </span>
              )}
            </div>
          ))}
        </div>
      ) : (
        <div className="flex items-end justify-between gap-2" style={{ height }}>
          {data.map((item, i) => (
            <div key={i} className="flex-1 flex flex-col items-center gap-2">
              <div className="w-full flex-1 flex items-end">
                <div
                  className="w-full rounded-t transition-all duration-500"
                  style={{
                    height: `${(item.value / max) * 100}%`,
                    backgroundColor: item.color || COLORS[i % COLORS.length],
                    minHeight: '4px'
                  }}
                />
              </div>
              <span className="text-xs text-gray-500 dark:text-gray-400 truncate w-full text-center">
                {item.label}
              </span>
              {showValues && (
                <span className="text-xs font-medium text-gray-700 dark:text-gray-200">
                  {item.value.toLocaleString()}
                </span>
              )}
            </div>
          ))}
        </div>
      )}
    </div>
  )
}

export function PieChart({
  data,
  title,
  size = 160,
  donut = false,
  showLegend = true,
  className = ''
}: PieChartProps) {
  const total = data.reduce((sum, d) => sum + d.value, 0)
  const radius = size / 2
  const innerRadius = donut ? radius * 0.6 : 0
  
  // Calculate pie segments
  const segments = useMemo(() => {
    let currentAngle = -90 // Start from top
    return data.map((item, i) => {
      const percentage = item.value / total
      const angle = percentage * 360
      const startAngle = currentAngle
      currentAngle += angle
      
      const startRad = (startAngle * Math.PI) / 180
      const endRad = ((startAngle + angle) * Math.PI) / 180
      
      const x1 = radius + radius * Math.cos(startRad)
      const y1 = radius + radius * Math.sin(startRad)
      const x2 = radius + radius * Math.cos(endRad)
      const y2 = radius + radius * Math.sin(endRad)
      
      const largeArc = angle > 180 ? 1 : 0
      
      const pathData = donut
        ? `M ${radius + innerRadius * Math.cos(startRad)} ${radius + innerRadius * Math.sin(startRad)}
           L ${x1} ${y1}
           A ${radius} ${radius} 0 ${largeArc} 1 ${x2} ${y2}
           L ${radius + innerRadius * Math.cos(endRad)} ${radius + innerRadius * Math.sin(endRad)}
           A ${innerRadius} ${innerRadius} 0 ${largeArc} 0 ${radius + innerRadius * Math.cos(startRad)} ${radius + innerRadius * Math.sin(startRad)}`
        : `M ${radius} ${radius}
           L ${x1} ${y1}
           A ${radius} ${radius} 0 ${largeArc} 1 ${x2} ${y2}
           Z`
      
      return {
        ...item,
        color: item.color || COLORS[i % COLORS.length],
        percentage,
        pathData
      }
    })
  }, [data, total, radius, innerRadius, donut])
  
  return (
    <div className={`bg-white dark:bg-gray-800 rounded-lg p-4 ${className}`}>
      {title && <h3 className="text-sm font-medium text-gray-700 dark:text-gray-200 mb-4">{title}</h3>}
      
      <div className="flex items-center gap-6">
        <svg width={size} height={size} className="flex-shrink-0">
          {segments.map((segment, i) => (
            <path
              key={i}
              d={segment.pathData}
              fill={segment.color}
              className="transition-all duration-300 hover:opacity-80 cursor-pointer"
            />
          ))}
          {donut && (
            <text
              x={radius}
              y={radius}
              textAnchor="middle"
              dominantBaseline="middle"
              className="text-2xl font-bold fill-gray-700 dark:fill-gray-200"
            >
              {total.toLocaleString()}
            </text>
          )}
        </svg>
        
        {showLegend && (
          <div className="space-y-2 min-w-0">
            {segments.map((segment, i) => (
              <div key={i} className="flex items-center gap-2">
                <div
                  className="w-3 h-3 rounded-full flex-shrink-0"
                  style={{ backgroundColor: segment.color }}
                />
                <span className="text-xs text-gray-500 dark:text-gray-400 truncate">
                  {segment.label}
                </span>
                <span className="text-xs font-medium text-gray-700 dark:text-gray-200 ml-auto">
                  {(segment.percentage * 100).toFixed(0)}%
                </span>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  )
}

export function LineChart({
  data,
  title,
  height = 150,
  showDots = true,
  showArea = true,
  color = '#0ea5e9',
  className = ''
}: LineChartProps) {
  const padding = 20
  const width = 300
  const chartHeight = height - padding * 2
  const chartWidth = width - padding * 2
  
  const maxValue = Math.max(...data.map(d => d.value))
  const minValue = Math.min(...data.map(d => d.value))
  const range = maxValue - minValue || 1
  
  const points = data.map((item, i) => ({
    x: padding + (i / (data.length - 1)) * chartWidth,
    y: padding + chartHeight - ((item.value - minValue) / range) * chartHeight,
    ...item
  }))
  
  const linePath = points.map((p, i) => `${i === 0 ? 'M' : 'L'} ${p.x} ${p.y}`).join(' ')
  const areaPath = `${linePath} L ${points[points.length - 1].x} ${height - padding} L ${padding} ${height - padding} Z`
  
  return (
    <div className={`bg-white dark:bg-gray-800 rounded-lg p-4 ${className}`}>
      {title && <h3 className="text-sm font-medium text-gray-700 dark:text-gray-200 mb-4">{title}</h3>}
      
      <svg viewBox={`0 0 ${width} ${height}`} className="w-full" style={{ maxHeight: height }}>
        {/* Grid lines */}
        {[0, 0.25, 0.5, 0.75, 1].map(ratio => (
          <line
            key={ratio}
            x1={padding}
            x2={width - padding}
            y1={padding + chartHeight * ratio}
            y2={padding + chartHeight * ratio}
            stroke="currentColor"
            strokeOpacity={0.1}
            className="text-gray-400"
          />
        ))}
        
        {/* Area */}
        {showArea && (
          <path d={areaPath} fill={color} fillOpacity={0.1} />
        )}
        
        {/* Line */}
        <path
          d={linePath}
          fill="none"
          stroke={color}
          strokeWidth={2}
          strokeLinecap="round"
          strokeLinejoin="round"
        />
        
        {/* Dots */}
        {showDots && points.map((point, i) => (
          <g key={i}>
            <circle
              cx={point.x}
              cy={point.y}
              r={4}
              fill={color}
              className="transition-all duration-200 hover:r-6"
            />
            <title>{`${point.label}: ${point.value}`}</title>
          </g>
        ))}
      </svg>
      
      {/* X-axis labels */}
      <div className="flex justify-between px-4 mt-2">
        {data.filter((_, i) => i % Math.ceil(data.length / 5) === 0 || i === data.length - 1).map((item, i) => (
          <span key={i} className="text-xs text-gray-400">{item.label}</span>
        ))}
      </div>
    </div>
  )
}

// Stats card component
interface StatCardProps {
  title: string
  value: string | number
  change?: number
  icon?: React.ReactNode
  color?: 'primary' | 'green' | 'red' | 'yellow' | 'purple'
}

const colorClasses = {
  primary: 'bg-primary-50 dark:bg-primary-900/30 text-primary-600 dark:text-primary-400',
  green: 'bg-green-50 dark:bg-green-900/30 text-green-600 dark:text-green-400',
  red: 'bg-red-50 dark:bg-red-900/30 text-red-600 dark:text-red-400',
  yellow: 'bg-yellow-50 dark:bg-yellow-900/30 text-yellow-600 dark:text-yellow-400',
  purple: 'bg-purple-50 dark:bg-purple-900/30 text-purple-600 dark:text-purple-400'
}

export function StatCard({ title, value, change, icon, color = 'primary' }: StatCardProps) {
  return (
    <div className="bg-white dark:bg-gray-800 rounded-lg p-4 shadow-sm">
      <div className="flex items-center justify-between">
        <span className="text-sm text-gray-500 dark:text-gray-400">{title}</span>
        {icon && (
          <div className={`p-2 rounded-lg ${colorClasses[color]}`}>
            {icon}
          </div>
        )}
      </div>
      <div className="mt-2 flex items-baseline gap-2">
        <span className="text-2xl font-bold text-gray-900 dark:text-white">
          {typeof value === 'number' ? value.toLocaleString() : value}
        </span>
        {change !== undefined && (
          <span className={`text-sm font-medium ${change >= 0 ? 'text-green-600' : 'text-red-600'}`}>
            {change >= 0 ? '+' : ''}{change}%
          </span>
        )}
      </div>
    </div>
  )
}
