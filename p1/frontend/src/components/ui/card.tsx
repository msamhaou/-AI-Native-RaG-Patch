import type { HTMLAttributes } from 'react'

type DivProps = HTMLAttributes<HTMLDivElement>
type HeadingProps = HTMLAttributes<HTMLHeadingElement>
type ParagraphProps = HTMLAttributes<HTMLParagraphElement>

export function Card({ className = '', ...props }: DivProps) {
  return (
    <div
      data-slot="card"
      className={`ui-card ${className}`.trim()}
      {...props}
    />
  )
}

export function CardHeader({ className = '', ...props }: DivProps) {
  return (
    <div
      data-slot="card-header"
      className={`ui-card-header ${className}`.trim()}
      {...props}
    />
  )
}

export function CardTitle({ className = '', ...props }: HeadingProps) {
  return (
    <h2
      data-slot="card-title"
      className={`ui-card-title ${className}`.trim()}
      {...props}
    />
  )
}

export function CardDescription({ className = '', ...props }: ParagraphProps) {
  return (
    <p
      data-slot="card-description"
      className={`ui-card-description ${className}`.trim()}
      {...props}
    />
  )
}

export function CardContent({ className = '', ...props }: DivProps) {
  return (
    <div
      data-slot="card-content"
      className={`ui-card-content ${className}`.trim()}
      {...props}
    />
  )
}
