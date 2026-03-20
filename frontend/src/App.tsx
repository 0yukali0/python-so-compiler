import { useState } from "react";
import { BuildForm } from "./components/BuildForm";
import { BuildLog } from "./components/BuildLog";
import { startBuild } from "./api";
import type { BuildRequest } from "./api";

type BuildStatus = "idle" | "building" | "success" | "failed";

export default function App() {
  const [taskId, setTaskId] = useState<string | null>(null);
  const [buildStatus, setBuildStatus] = useState<BuildStatus>("idle");
  const [error, setError] = useState<string | null>(null);

  async function handleSubmit(req: BuildRequest) {
    setError(null);
    setBuildStatus("building");
    try {
      const res = await startBuild(req);
      setTaskId(res.task_id);
    } catch (e) {
      setError(String(e));
      setBuildStatus("idle");
    }
  }

  function handleBuildComplete(status: string) {
    setBuildStatus(status === "success" ? "success" : "failed");
  }

  function handleReset() {
    setTaskId(null);
    setBuildStatus("idle");
    setError(null);
  }

  return (
    <div className="min-h-screen bg-gray-50 flex items-start justify-center pt-12 px-4">
      <div className="w-full max-w-2xl">
        <div className="mb-8 text-center">
          <h1 className="text-3xl font-bold text-gray-900">PySOBuilder</h1>
          <p className="mt-2 text-gray-500 text-sm">
            將 Python 專案編譯為 .so 並打包為 Docker image
          </p>
        </div>

        <div className="bg-white shadow-sm rounded-xl border border-gray-200 p-6">
          {buildStatus === "success" && (
            <div className="mb-5 flex items-center justify-between bg-green-50 border border-green-200 rounded-lg px-4 py-3">
              <span className="text-green-700 text-sm font-medium">✓ 建置成功！</span>
              <button onClick={handleReset} className="text-xs text-green-600 hover:underline">
                重新建置
              </button>
            </div>
          )}
          {buildStatus === "failed" && (
            <div className="mb-5 flex items-center justify-between bg-red-50 border border-red-200 rounded-lg px-4 py-3">
              <span className="text-red-700 text-sm font-medium">✗ 建置失敗，請查看日誌</span>
              <button onClick={handleReset} className="text-xs text-red-600 hover:underline">
                重新建置
              </button>
            </div>
          )}
          {error && (
            <div className="mb-5 bg-red-50 border border-red-200 rounded-lg px-4 py-3">
              <p className="text-red-700 text-sm">{error}</p>
            </div>
          )}

          <BuildForm
            onSubmit={handleSubmit}
            disabled={buildStatus === "building"}
          />

          {taskId && (
            <BuildLog taskId={taskId} onComplete={handleBuildComplete} />
          )}
        </div>
      </div>
    </div>
  );
}
