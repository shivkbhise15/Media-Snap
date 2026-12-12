import { Instagram, Sparkles, Youtube } from "lucide-react";

export function Header({ detectedPlatform }) {
  const isYouTube = detectedPlatform === "youtube";
  const isInstagram = detectedPlatform === "instagram";

  return (
    <header className="text-center space-y-5">
      <div className="inline-flex items-center gap-3">
        <div className="relative flex h-11 w-11 items-center justify-center rounded-2xl bg-gradient-to-br from-indigo-500 via-violet-500 to-fuchsia-500 shadow-lg shadow-indigo-500/25 ring-1 ring-white/15">
          <Sparkles className="h-5 w-5 text-white" />
        </div>
        <div className="text-left">
          <h1 className="text-2xl sm:text-3xl font-bold tracking-tight bg-gradient-to-r from-white via-zinc-100 to-zinc-400 bg-clip-text text-transparent">
            MediaSnap
          </h1>
          <p className="text-xs text-zinc-400">Fast, clean media downloader</p>
        </div>
      </div>

      <p className="text-sm sm:text-base text-zinc-400 max-w-md mx-auto leading-relaxed">
        Paste a public YouTube video or Instagram Reel link to preview metadata and save in original quality.
      </p>

      {/* Platform Indicators */}
      <div className="flex items-center justify-center gap-3">
        <div
          className={`inline-flex items-center gap-2 rounded-full px-3.5 py-1.5 text-xs font-medium border transition-all duration-300 ${
            isYouTube
              ? "border-red-500/50 bg-red-500/15 text-red-300 shadow-sm shadow-red-500/20"
              : "border-zinc-800 bg-zinc-900/70 text-zinc-400"
          }`}
        >
          <Youtube className={`h-3.5 w-3.5 ${isYouTube ? "text-red-400" : "text-zinc-500"}`} />
          <span>YouTube</span>
          {isYouTube && <span className="h-1.5 w-1.5 rounded-full bg-red-400 animate-pulse" />}
        </div>

        <div
          className={`inline-flex items-center gap-2 rounded-full px-3.5 py-1.5 text-xs font-medium border transition-all duration-300 ${
            isInstagram
              ? "border-pink-500/50 bg-pink-500/15 text-pink-300 shadow-sm shadow-pink-500/20"
              : "border-zinc-800 bg-zinc-900/70 text-zinc-400"
          }`}
        >
          <Instagram className={`h-3.5 w-3.5 ${isInstagram ? "text-pink-400" : "text-zinc-500"}`} />
          <span>Instagram Reels</span>
          {isInstagram && <span className="h-1.5 w-1.5 rounded-full bg-pink-400 animate-pulse" />}
        </div>
      </div>
    </header>
  );
}
