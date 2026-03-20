import { useEffect, useRef, useState } from "react";
import { createLogStream } from "../api";

interface Props {
  taskId: string;
  onComplete: (status: string) => void;
}

export function BuildLog({ taskId, onComplete }: Props) {
  const [lines, setLines] = useState<string[]>([]);
  const [disconnected, setDisconnected] = useState(false);
  const bottomRef = useRef<HTMLDivElement>(null);
  const esRef = useRef<EventSource | null>(null);

  function connect() {
    setDisconnected(false);
    esRef.current = createLogStream(
      taskId,
      (line) => setLines((prev) => [...prev, line]),
      (status) => {
        onComplete(status);
      },
      () => {
        setDisconnected(true);
      }
    );
  }

  useEffect(() => {
    connect();
    return () => esRef.current?.close();
  }, [taskId]);

  // Auto-scroll to bottom
  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [lines]);

  return (
    <div className="mt-6">
      <div className="flex items-center justify-between mb-2">
        <h2 className="text-sm font-semibold text-gray-700">建置日誌</h2>
        {disconnected && (
          <button
            onClick={connect}
            className="text-xs text-indigo-600 hover:underline"
          >
            重新連線
          </button>
        )}
      </div>
      <div className="bg-gray-900 rounded-lg p-4 h-80 overflow-y-auto font-mono text-xs text-gray-200 space-y-0.5">
        {lines.length === 0 && (
          <p className="text-gray-500">等待日誌...</p>
        )}
        {lines.map((line, i) => (
          <div
            key={i}
            className={
              line.startsWith("[error]")
                ? "text-red-400"
                : line.startsWith("[warn]")
                ? "text-yellow-400"
                : line.startsWith("[done]") || line.startsWith("[info] Successfully")
                ? "text-green-400"
                : line.startsWith("[step]")
                ? "text-cyan-400 font-semibold"
                : "text-gray-200"
            }
          >
            {line}
          </div>
        ))}
        {disconnected && (
          <p className="text-yellow-400">⚠ 連線已中斷，點擊上方「重新連線」繼續接收日誌。</p>
        )}
        <div ref={bottomRef} />
      </div>
    </div>
  );
}
