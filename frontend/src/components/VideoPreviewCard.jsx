import { Clock, Download, Film, Loader2, User } from "lucide-react";
import { PlatformBadge } from "./PlatformBadge";

const ALL_QUALITIES = ["360p", "480p", "720p", "1080p"];

export function VideoPreviewCard({
  info,
  selectedQuality,
  onSelectQuality,
  onDownload,
  isDownloading,
}) {
  const supported = new Set(
    info.available_qualities?.length ? info.available_qualities : ALL_QUALITIES
  );

  return (
    <div className="rounded-2xl border border-zinc-800/80 bg-zinc-900/60 backdrop-blur-xl p-4 sm:p-5 shadow-2xl shadow-black/40 transition-all duration-300">
      <div className="flex flex-col sm:flex-row gap-4 sm:gap-5">
        {/* Thumbnail */}
        <div className="relative w-full sm:w-52 shrink-0 aspect-video sm:aspect-[16/10] rounded-xl overflow-hidden bg-zinc-950 border border-zinc-800/80">
          {info.thumbnail ? (
            <img
              src={info.thumbnail}
              alt={info.title}
              className="h-full w-full object-cover"
              referrerPolicy="no-referrer"
            />
          ) : (
            <div className="flex h-full w-full items-center justify-center text-zinc-600">
              <Film className="h-8 w-8" />
            </div>
          )}
          {info.duration_string && (
            <span className="absolute bottom-2 right-2 inline-flex items-center gap-1 rounded-md bg-black/80 px-2 py-0.5 text-[11px] font-medium text-zinc-100 backdrop-blur-sm">
              <Clock className="h-3 w-3 text-zinc-400" />
              {info.duration_string}
            </span>
          )}
        </div>

        {/* Metadata & Controls */}
        <div className="flex flex-1 flex-col justify-between min-w-0 space-y-3">
          <div className="space-y-2">
            <div className="flex flex-wrap items-center gap-2">
              <PlatformBadge platform={info.platform} />
              {info.uploader && (
                <span className="inline-flex items-center gap-1 text-xs text-zinc-400 truncate max-w-[200px]">
                  <User className="h-3 w-3 text-zinc-500 shrink-0" />
                  <span className="truncate">{info.uploader}</span>
                </span>
              )}
            </div>

            <h2 className="text-base sm:text-lg font-semibold text-zinc-100 leading-snug line-clamp-2">
              {info.title}
            </h2>
          </div>

          {/* Quality Selector */}
          <div className="space-y-2 pt-1">
            <div className="flex items-center justify-between">
              <span className="text-xs font-medium text-zinc-400">Select Quality</span>
              <span className="text-[11px] text-zinc-500">MP4 • Original Audio</span>
            </div>

            <div className="grid grid-cols-4 gap-2">
              {ALL_QUALITIES.map((q) => {
                const isAvailable = supported.has(q);
                const isSelected = selectedQuality === q;
                return (
                  <button
                    key={q}
                    type="button"
                    disabled={!isAvailable || isDownloading}
                    onClick={() => onSelectQuality(q)}
                    className={`rounded-lg py-1.5 text-xs font-medium transition-all border ${
                      isSelected
                        ? "bg-indigo-500/20 border-indigo-500/60 text-indigo-200 shadow-sm shadow-indigo-500/20"
                        : isAvailable
                        ? "bg-zinc-950/70 border-zinc-800 text-zinc-300 hover:border-zinc-700 hover:text-white"
                        : "bg-zinc-950/30 border-zinc-800/40 text-zinc-600 cursor-not-allowed line-through"
                    }`}
                  >
                    {q}
                  </button>
                );
              })}
            </div>
          </div>
        </div>
      </div>

      {/* Prominent Download Action */}
      <div className="mt-4 pt-4 border-t border-zinc-800/70">
        <button
          type="button"
          disabled={isDownloading}
          onClick={onDownload}
          className="w-full inline-flex items-center justify-center gap-2 rounded-xl bg-gradient-to-r from-indigo-500 via-violet-500 to-indigo-500 hover:from-indigo-400 hover:via-violet-400 hover:to-indigo-400 disabled:opacity-60 disabled:cursor-not-allowed px-5 py-3 text-sm font-semibold text-white shadow-lg shadow-indigo-500/25 transition-all duration-200 active:scale-[0.99]"
        >
          {isDownloading ? (
            <>
              <Loader2 className="h-4 w-4 animate-spin" />
              <span>Preparing Download...</span>
            </>
          ) : (
            <>
              <Download className="h-4 w-4" />
              <span>Download {selectedQuality} Video</span>
            </>
          )}
        </button>
      </div>
    </div>
  );
}
