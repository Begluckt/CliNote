import * as React from 'react'
import { cva, type VariantProps } from 'class-variance-authority'
import { cn } from '@/lib/utils'

const badgeVariants = cva(
  'inline-flex items-center rounded-full px-2.5 py-0.5 text-xs font-semibold transition-colors',
  {
    variants: {
      variant: {
        default:
          'border border-primary bg-primary-50 text-primary hover:bg-primary-100',
        secondary:
          'border border-border bg-surface-secondary text-navy hover:bg-gray-200',
        destructive:
          'border border-danger bg-red-50 text-danger hover:bg-red-100',
        success:
          'border border-success bg-green-50 text-success hover:bg-green-100',
        warning:
          'border border-warning bg-amber-50 text-warning hover:bg-amber-100',
        outline: 'text-foreground',
      },
    },
    defaultVariants: {
      variant: 'default',
    },
  }
)

export interface BadgeProps
  extends React.HTMLAttributes<HTMLDivElement>,
    VariantProps<typeof badgeVariants> {}

function Badge({ className, variant, ...props }: BadgeProps) {
  return (
    <div className={cn(badgeVariants({ variant }), className)} {...props} />
  )
}

export { Badge, badgeVariants }
