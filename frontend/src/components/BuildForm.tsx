import { useState } from "react";
import type { BuildRequest } from "../api";

interface Props {
  onSubmit: (req: BuildRequest) => void;
  disabled: boolean;
}

type SourceType = "git" | "local";

export function BuildForm({ onSubmit, disabled }: Props) {
  const [sourceType, setSourceType] = useState<SourceType>("git");
  const [source, setSource] = useState("");
  const [ref, setRef] = useState("");
  const [subdir, setSubdir] = useState("");
  const [imageName, setImageName] = useState("");
  const [tag, setTag] = useState("latest");
  const [errors, setErrors] = useState<Record<string, string>>({});

  function validate(): boolean {
    const errs: Record<string, string> = {};
    if (!source.trim()) errs.source = "請輸入來源";
    if (sourceType === "git" && !source.startsWith("http")) {
      errs.source = "Git URL 須以 http:// 或 https:// 開頭";
    }
    if (!imageName.trim()) errs.imageName = "Image 名稱為必填";
    setErrors(errs);
    return Object.keys(errs).length === 0;
  }

  function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    if (!validate()) return;
    onSubmit({
      source: source.trim(),
      ref: ref.trim() || undefined,
      image_name: imageName.trim(),
      tag: tag.trim() || "latest",
      subdir: subdir.trim() || undefined,
    });
  }

  return (
    <form onSubmit={handleSubmit} className="space-y-5">
      {/* Source type toggle */}
      <div className="flex rounded-lg overflow-hidden border border-gray-300 w-fit">
        {(["git", "local"] as SourceType[]).map((type) => (
          <button
            key={type}
            type="button"
            onClick={() => { setSourceType(type); setSource(""); setErrors({}); }}
            className={`px-4 py-2 text-sm font-medium transition-colors ${
              sourceType === type
                ? "bg-indigo-600 text-white"
                : "bg-white text-gray-600 hover:bg-gray-50"
            }`}
          >
            {type === "git" ? "Git URL" : "本地路徑"}
          </button>
        ))}
      </div>

      {/* Source input */}
      <div>
        <label className="block text-sm font-medium text-gray-700 mb-1">
          {sourceType === "git" ? "Git HTTPS URL" : "本地路徑"}
        </label>
        <input
          type="text"
          value={source}
          onChange={(e) => setSource(e.target.value)}
          placeholder={
            sourceType === "git"
              ? "https://github.com/user/repo"
              : "/home/user/my-project"
          }
          className={`w-full px-3 py-2 border rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500 ${
            errors.source ? "border-red-400" : "border-gray-300"
          }`}
          disabled={disabled}
        />
        {errors.source && (
          <p className="mt-1 text-xs text-red-500">{errors.source}</p>
        )}
      </div>

      {/* Ref (git only) */}
      {sourceType === "git" && (
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">
            Ref <span className="text-gray-400 font-normal">(branch / tag / commit，可留空)</span>
          </label>
          <input
            type="text"
            value={ref}
            onChange={(e) => setRef(e.target.value)}
            placeholder="main"
            className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500"
            disabled={disabled}
          />
        </div>
      )}

      {/* Subdir */}
      <div>
        <label className="block text-sm font-medium text-gray-700 mb-1">
          子目錄 <span className="text-gray-400 font-normal">(Python 專案所在子目錄，可留空)</span>
        </label>
        <input
          type="text"
          value={subdir}
          onChange={(e) => setSubdir(e.target.value)}
          placeholder="services/api"
          className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500"
          disabled={disabled}
        />
      </div>

      {/* Image name & tag */}
      <div className="flex gap-3">
        <div className="flex-1">
          <label className="block text-sm font-medium text-gray-700 mb-1">
            Image 名稱 <span className="text-red-500">*</span>
          </label>
          <input
            type="text"
            value={imageName}
            onChange={(e) => setImageName(e.target.value)}
            placeholder="my-app"
            className={`w-full px-3 py-2 border rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500 ${
              errors.imageName ? "border-red-400" : "border-gray-300"
            }`}
            disabled={disabled}
          />
          {errors.imageName && (
            <p className="mt-1 text-xs text-red-500">{errors.imageName}</p>
          )}
        </div>
        <div className="w-32">
          <label className="block text-sm font-medium text-gray-700 mb-1">Tag</label>
          <input
            type="text"
            value={tag}
            onChange={(e) => setTag(e.target.value)}
            placeholder="latest"
            className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500"
            disabled={disabled}
          />
        </div>
      </div>

      <button
        type="submit"
        disabled={disabled}
        className="w-full py-2.5 px-4 bg-indigo-600 hover:bg-indigo-700 disabled:opacity-50 disabled:cursor-not-allowed text-white font-medium rounded-lg text-sm transition-colors"
      >
        {disabled ? "建置中..." : "開始建置"}
      </button>
    </form>
  );
}
