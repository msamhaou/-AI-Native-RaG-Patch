import type { HTMLAttributes } from 'react'

type TableProps = HTMLAttributes<HTMLTableElement>
type TableSectionProps = HTMLAttributes<HTMLTableSectionElement>
type TableRowProps = HTMLAttributes<HTMLTableRowElement>
type TableCellProps = HTMLAttributes<HTMLTableCellElement>

export function Table({ className = '', ...props }: TableProps) {
  return (
    <div className="ui-table-container">
      <table className={`ui-table ${className}`.trim()} {...props} />
    </div>
  )
}

export function TableHeader({ className = '', ...props }: TableSectionProps) {
  return <thead className={`ui-table-header ${className}`.trim()} {...props} />
}

export function TableBody({ className = '', ...props }: TableSectionProps) {
  return <tbody className={`ui-table-body ${className}`.trim()} {...props} />
}

export function TableRow({ className = '', ...props }: TableRowProps) {
  return <tr className={`ui-table-row ${className}`.trim()} {...props} />
}

export function TableHead({ className = '', ...props }: TableCellProps) {
  return <th className={`ui-table-head ${className}`.trim()} {...props} />
}

export function TableCell({ className = '', ...props }: TableCellProps) {
  return <td className={`ui-table-cell ${className}`.trim()} {...props} />
}
