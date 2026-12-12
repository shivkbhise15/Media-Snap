import { CheckCircle2, Loader2 } from "lucide-react";
import { formatBytes } from "../utils/urlDetector";

const STATUS_LABELS = {
  queued: "Queued for download...",
  downloading: "Downloading media...",
  processing: "Merging video & audio...",
  ready: "Download ready! Saving file...",
};

export function ProgressBar({ jobStatus }) {
  if (!jobStatus) return null;

  const { status, progress = 0, speed, eta, filesize } = jobStatus;
  const isReady = status === "ready";
  const label = STATUS_LABELS[status] || "Processing...";

  return (
    <div className="rounded-2xl border border-zinc-800/80 bg-zinc-900/60 backdrop-blur-xl p-4 space-y-3">
      <div className="flex items-center justify-between text-xs">
        <div className="flex items-center gap-2 font-medium text-zinc-200">
          {isReady ? (
            <CheckCircle2 className="h-4 w-4 text-emerald-400 shrink-0" />
          ) : (
            <Loader2 className="h-4 w-4 text-indigo-400 animate-spin shrink-0" />
          )}
          <span>{label}</span>
        </div>
        <span className="font-mono text-zinc-300">{Math.round(progress)}%</span>
      </div>

      <div className="h-2 w-full overflow-hidden rounded-full bg-zinc-800">
        <div
          className={`h-full rounded-full transition-all duration-300 ${
            isReady
              ? "bg-gradient-to-r from-emerald-500 to-teal-400"
              : "bg-gradient-to-r from-indigo-500 via-violet-500 to-fuchsia-500"
          }`}
          style={{ width: `${Math.min(100, Math.max(4, progress))}%` }}
        />
      </div>

      {(speed || eta || filesize) && (
        <div className="flex items-center justify-between text-[11px] text-zinc-400">
          <span>{speed ? `Speed: ${speed}` : filesize ? `Size: ${formatBytes(filesize)}` : ""}</span>
          <span>{eta ? `ETA: ${eta}` : ""}</span>
        </div>
      )}
    </div>
  );
}
