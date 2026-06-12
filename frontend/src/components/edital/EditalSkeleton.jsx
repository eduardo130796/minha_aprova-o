import { cn } from '@/lib/utils';

function Bone({ className }) {
  return (
    <div className={cn('rounded bg-muted/60 animate-pulse', className)} />
  );
}

function SkeletonHero() {
  return (
    <div className="rounded-xl border border-border/60 bg-card p-6 sm:p-8">
      <div className="flex flex-col sm:flex-row gap-8 items-start">
        <div className="shrink-0 mx-auto sm:mx-0">
          <div className="w-[140px] h-[140px] rounded-full border-[7px] border-muted animate-pulse" />
        </div>
        <div className="flex-1 grid grid-cols-2 sm:grid-cols-4 gap-x-8 gap-y-5 w-full">
          {Array.from({ length: 8 }).map((_, i) => (
            <div key={i} className="space-y-1.5">
              <Bone className="h-2 w-20" />
              <Bone className={cn('h-7', i < 2 ? 'w-24' : 'w-14')} />
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}

function SkeletonCard() {
  return (
    <div className="rounded-xl border border-border/60 bg-card p-5 space-y-3">
      <div className="flex items-start justify-between">
        <div className="space-y-2 flex-1">
          <Bone className="h-3 w-16 rounded-full" />
          <Bone className="h-4 w-48" />
        </div>
        <Bone className="w-4 h-4 shrink-0" />
      </div>
      <div className="space-y-2">
        <Bone className="h-1.5 w-full rounded-full" />
        <Bone className="h-1.5 w-3/4 rounded-full" />
        <Bone className="h-1.5 w-5/6 rounded-full" />
      </div>
    </div>
  );
}

export default function EditalSkeleton() {
  return (
    <div className="space-y-6">
      <SkeletonHero />
      <div className="flex gap-2">
        {Array.from({ length: 5 }).map((_, i) => (
          <Bone key={i} className="h-7 w-24 rounded-full" />
        ))}
      </div>
      <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
        {Array.from({ length: 4 }).map((_, i) => (
          <Bone key={i} className="h-20 rounded-lg" />
        ))}
      </div>
      <div className="space-y-3">
        {Array.from({ length: 4 }).map((_, i) => (
          <SkeletonCard key={i} />
        ))}
      </div>
    </div>
  );
}