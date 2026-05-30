import { cn } from '@/lib/utils'

interface GlassCardProps {
  children: React.ReactNode;
  className?: string;
  glow?: 'none' | 'accent' | 'cyan';
  intensity?: 'low' | 'medium' | 'high';
}

export function GlassCard({ 
  children, 
  className, 
  glow = 'none',
  intensity = 'medium' 
}: GlassCardProps) {
  const intensityClasses = {
    low: 'bg-apex-bg/50 backdrop-blur-sm',
    medium: 'glass',
    high: 'glass-strong',
  }

  return (
    <div className={cn('relative', className)}>
      {glow !== 'none' && (
        <div 
          className={cn(
            'absolute -inset-[1px] rounded-lg opacity-0 transition-opacity duration-500',
            glow === 'accent' && 'bg-gradient-to-r from-apex-accent to-apex-accent-dim',
            glow === 'cyan' && 'bg-gradient-to-r from-apex-cyan to-blue-500',
            'group-hover:opacity-100'
          )}
        />
      )}
      <div className={cn(
        'relative rounded-lg p-6',
        intensityClasses[intensity],
        'border border-apex-border/50',
        'transition-all duration-300',
        glow !== 'none' && 'group'
      )}>
        {children}
      </div>
    </div>
  )
}
