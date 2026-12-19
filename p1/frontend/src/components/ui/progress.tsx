type ProgressProps = {
  value: number
  className?: string
}

export function Progress({ value, className = '' }: ProgressProps) {
  const normalizedValue = Math.min(100, Math.max(0, value))
  return (
    <div
      className={`ui-progress ${className}`.trim()}
      role="progressbar"
      aria-valuemin={0}
      aria-valuemax={100}
      aria-valuenow={normalizedValue}
    >
      <div
        className="ui-progress-indicator"
        style={{ transform: `translateX(-${100 - normalizedValue}%)` }}
      />
    </div>
  )
}
