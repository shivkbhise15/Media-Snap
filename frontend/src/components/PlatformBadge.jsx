import { Instagram, Youtube } from "lucide-react";

export function PlatformBadge({ platform }) {
  if (platform === "youtube") {
    return (
      <span className="inline-flex items-center gap-1.5 rounded-full bg-red-500/15 border border-red-500/30 px-2.5 py-0.5 text-xs font-medium text-red-300">
        <Youtube className="h-3.5 w-3.5 text-red-400" />
        YouTube
      </span>
    );
  }

  return (
    <span className="inline-flex items-center gap-1.5 rounded-full bg-pink-500/15 border border-pink-500/30 px-2.5 py-0.5 text-xs font-medium text-pink-300">
      <Instagram className="h-3.5 w-3.5 text-pink-400" />
      Instagram
    </span>
  );
}
