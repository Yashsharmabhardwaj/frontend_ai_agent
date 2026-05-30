import { forwardRef } from 'react'
import { cn } from '@/lib/utils'

interface ButtonProps extends React.ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: 'primary' | 'secondary' | 'ghost'
  size?: 'sm' | 'md' | 'lg'
  magnetic?: boolean;
}

export const Button = forwardRef<HTMLButtonElement, ButtonProps>(
  ({ className, variant = 'primary', size = 'md', magnetic = false, children, ...props }, ref) => {
    return (
      <button
        ref={ref}
        className={cn(
          'magnetic-button relative font-display font-medium tracking-wide transition-all duration-300',
          'focus:outline-none focus:ring-2 focus:ring-apex-accent focus:ring-offset-2 focus:ring-offset-apex-bg',
          // Variants
          variant === 'primary' && [
            'bg-apex-accent text-apex-bg',
            'hover:bg-apex-accent-dim hover:shadow-[0_0_30px_rgba(220,50,32,0.3)]',
          ],
          variant === 'secondary' && [
            'border border-apex-border bg-apex-bg-2 text-apex-text',
            'hover:border-apex-accent hover:text-apex-accent',
          ],
          variant === 'ghost' && [
            'text-apex-text hover:text-apex-accent',
          ],
          // Sizes
          size === 'sm' && 'px-4 py-2 text-xs',
          size === 'md' && 'px-6 py-3 text-sm',
          size === 'lg' && 'px-8 py-4 text-base',
          className
        )}
        {...props}
      >
        <span className="relative z-10">{children}</span>
        {variant === 'primary' && (
          <span className="absolute inset-0 bg-gradient-to-r from-apex-accent to-apex-accent-dim opacity-0 transition-opacity duration-300 group-hover:opacity-100" />
        )}
      </button>
    )
  }
)

Button.displayName = 'Button'
