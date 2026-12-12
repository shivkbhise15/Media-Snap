import { useEffect, useRef, useState } from "react";
import { AlertCircle, Link2, Loader2, ShieldCheck, X } from "lucide-react";
import { Header } from "./components/Header";
import { ProgressBar } from "./components/ProgressBar";
import { VideoPreviewCard } from "./components/VideoPreviewCard";
import {
  fetchJobStatus,
  fetchMediaInfo,
  getDownloadFileUrl,
  startDownloadJob,
} from "./utils/api";
import { detectPlatform } from "./utils/urlDetector";

function pickDefaultQuality(availableQualities = []) {
  if (availableQualities.includes("720p")) return "720p";
  if (availableQualities.length > 0) {
    return availableQualities[availableQualities.length - 1];
  }
  return "720p";
}

export default function App() {
  const [url, setUrl] = useState("");
  const [detectedPlatform, setDetectedPlatform] = useState(null);
  const [mediaInfo, setMediaInfo] = useState(null);
  const [selectedQuality, setSelectedQuality] = useState("720p");
  const [isFetchingInfo, setIsFetchingInfo] = useState(false);
  const [isDownloading, setIsDownloading] = useState(false);
  const [jobStatus, setJobStatus] = useState(null);
  const [error, setError] = useState("");

  const pollTimerRef = useRef(null);
  const fetchCounterRef = useRef(0);

  const stopPolling = () => {
    if (pollTimerRef.current) {
      clearInterval(pollTimerRef.current);
      pollTimerRef.current = null;
    }
  };

  useEffect(() => {
    return () => stopPolling();
  }, []);

  // Automatically detect platform and fetch metadata when a valid URL is entered
  useEffect(() => {
    const trimmed = url.trim();
    const platform = detectPlatform(trimmed);
    setDetectedPlatform(platform);

    if (!trimmed) {
      setMediaInfo(null);
      setError("");
      setJobStatus(null);
      return;
    }

    if (!platform) {
      setMediaInfo(null);
      return;
    }

    const requestId = ++fetchCounterRef.current;
    const timer = setTimeout(async () => {
      setIsFetchingInfo(true);
      setError("");
      setJobStatus(null);

      try {
        const info = await fetchMediaInfo(platform, trimmed);
        if (fetchCounterRef.current !== requestId) return;
        setMediaInfo(info);
        setSelectedQuality(pickDefaultQuality(info.available_qualities));
      } catch (err) {
        if (fetchCounterRef.current !== requestId) return;
        setMediaInfo(null);
        setError(err.message || "Unable to fetch video metadata.");
      } finally {
        if (fetchCounterRef.current === requestId) {
          setIsFetchingInfo(false);
        }
      }
    }, 400);

    return () => clearTimeout(timer);
  }, [url]);

  const handleClear = () => {
    stopPolling();
    fetchCounterRef.current += 1;
    setUrl("");
    setDetectedPlatform(null);
    setMediaInfo(null);
    setSelectedQuality("720p");
    setIsFetchingInfo(false);
    setIsDownloading(false);
    setJobStatus(null);
    setError("");
  };

  const triggerBrowserDownload = (platform, jobId, filename) => {
    const link = document.createElement("a");
    link.href = getDownloadFileUrl(platform, jobId);
    link.setAttribute("download", filename || "mediasnap_video.mp4");
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
  };

  const handleDownload = async () => {
    const trimmed = url.trim();
    const platform = detectPlatform(trimmed);

    if (!platform) {
      setError("Please enter a valid YouTube video or Instagram Reel URL.");
      return;
    }

    stopPolling();
    setError("");
    setIsDownloading(true);
    setJobStatus({ status: "queued", progress: 2 });

    try {
      const job = await startDownloadJob(platform, trimmed, selectedQuality);

      pollTimerRef.current = setInterval(async () => {
        try {
          const status = await fetchJobStatus(platform, job.job_id);
          setJobStatus(status);

          if (status.status === "ready") {
            stopPolling();
            setIsDownloading(false);
            triggerBrowserDownload(platform, job.job_id, status.filename);
          } else if (status.status === "error") {
            stopPolling();
            setIsDownloading(false);
            setJobStatus(null);
            setError(status.error || "Download failed. Please try again.");
          }
        } catch (pollErr) {
          stopPolling();
          setIsDownloading(false);
          setJobStatus(null);
          setError(pollErr.message || "Lost connection while checking download progress.");
        }
      }, 750);
    } catch (err) {
      setIsDownloading(false);
      setJobStatus(null);
      setError(err.message || "Could not start download.");
    }
  };

  const handleFormSubmit = async (e) => {
    e.preventDefault();
    const trimmed = url.trim();
    if (!trimmed) {
      setError("Please paste a YouTube or Instagram Reel URL first.");
      return;
    }
    const platform = detectPlatform(trimmed);
    if (!platform) {
      setError("Unsupported URL. Please enter a public YouTube video or Instagram Reel link.");
      return;
    }
    if (!mediaInfo && !isFetchingInfo) {
      setIsFetchingInfo(true);
      setError("");
      try {
        const info = await fetchMediaInfo(platform, trimmed);
        setMediaInfo(info);
        setSelectedQuality(pickDefaultQuality(info.available_qualities));
      } catch (err) {
        setError(err.message || "Unable to fetch video metadata.");
      } finally {
        setIsFetchingInfo(false);
      }
      return;
    }
    if (mediaInfo && !isDownloading) {
      await handleDownload();
    }
  };

  return (
    <div className="relative min-h-screen overflow-hidden bg-zinc-950 text-zinc-100 flex flex-col justify-between px-4 py-10 sm:py-16">
      {/* Subtle SaaS ambient background gradients */}
      <div className="pointer-events-none fixed inset-0 overflow-hidden">
        <div className="absolute -top-40 left-1/2 -translate-x-1/2 h-96 w-[42rem] rounded-full bg-indigo-600/15 blur-[120px]" />
        <div className="absolute bottom-0 right-1/4 h-72 w-96 rounded-full bg-fuchsia-600/10 blur-[120px]" />
      </div>

      <main className="relative z-10 w-full max-w-2xl mx-auto space-y-6 my-auto">
        <Header detectedPlatform={detectedPlatform} />

        {/* URL Input Card */}
        <form onSubmit={handleFormSubmit} className="space-y-3">
          <div className="relative flex items-center rounded-2xl border border-zinc-800 bg-zinc-900/75 backdrop-blur-xl p-1.5 shadow-xl shadow-black/30 focus-within:border-indigo-500/60 focus-within:ring-2 focus-within:ring-indigo-500/20 transition-all">
            <div className="pl-3.5 pr-2 text-zinc-500">
              <Link2 className="h-4 w-4" />
            </div>

            <input
              type="url"
              value={url}
              onChange={(e) => setUrl(e.target.value)}
              placeholder="Paste YouTube or Instagram Reel URL..."
              aria-label="Video URL"
              className="w-full bg-transparent py-2.5 text-sm sm:text-base text-zinc-100 placeholder:text-zinc-500 focus:outline-none"
            />

            {url && (
              <button
                type="button"
                onClick={handleClear}
                title="Clear input"
                className="mr-1.5 inline-flex items-center gap-1 rounded-xl px-2.5 py-1.5 text-xs font-medium text-zinc-400 hover:text-zinc-100 hover:bg-zinc-800/80 transition-colors"
              >
                <X className="h-3.5 w-3.5" />
                <span className="hidden sm:inline">Clear</span>
              </button>
            )}

            <button
              type="submit"
              disabled={!url.trim() || isFetchingInfo || isDownloading}
              className="shrink-0 rounded-xl bg-zinc-100 hover:bg-white disabled:bg-zinc-800 disabled:text-zinc-500 text-zinc-950 px-4 py-2.5 text-xs sm:text-sm font-semibold transition-colors"
            >
              {isFetchingInfo ? (
                <span className="inline-flex items-center gap-1.5">
                  <Loader2 className="h-3.5 w-3.5 animate-spin" />
                  Fetching
                </span>
              ) : mediaInfo ? (
                "Download"
              ) : (
                "Fetch Info"
              )}
            </button>
          </div>
        </form>

        {/* Error Message */}
        {error && (
          <div
            role="alert"
            className="flex items-start gap-3 rounded-2xl border border-red-500/30 bg-red-500/10 px-4 py-3 text-sm text-red-200"
          >
            <AlertCircle className="h-4 w-4 text-red-400 shrink-0 mt-0.5" />
            <p className="leading-relaxed">{error}</p>
          </div>
        )}

        {/* Loading skeleton while fetching metadata */}
        {isFetchingInfo && !mediaInfo && (
          <div className="rounded-2xl border border-zinc-800/80 bg-zinc-900/50 p-5 flex items-center justify-center gap-3 text-sm text-zinc-400">
            <Loader2 className="h-4 w-4 animate-spin text-indigo-400" />
            <span>Fetching video metadata...</span>
          </div>
        )}

        {/* Video Preview Card */}
        {mediaInfo && (
          <VideoPreviewCard
            info={mediaInfo}
            selectedQuality={selectedQuality}
            onSelectQuality={setSelectedQuality}
            onDownload={handleDownload}
            isDownloading={isDownloading}
          />
        )}

        {/* Download Progress */}
        <ProgressBar jobStatus={jobStatus} />
      </main>

      <footer className="relative z-10 mt-10 text-center text-xs text-zinc-500 flex items-center justify-center gap-1.5">
        <ShieldCheck className="h-3.5 w-3.5 text-zinc-600" />
        <span>Only download publicly accessible content you own or have permission to save.</span>
      </footer>
    </div>
  );
}
