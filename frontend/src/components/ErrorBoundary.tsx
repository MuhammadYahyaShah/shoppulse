import React from "react";

interface State {
  hasError: boolean;
  message: string;
}

export class ErrorBoundary extends React.Component<{ children: React.ReactNode }, State> {
  state: State = { hasError: false, message: "" };

  static getDerivedStateFromError(error: Error): State {
    return { hasError: true, message: error.message || "Unexpected render error" };
  }

  render() {
    if (this.state.hasError) {
      return (
        <div className="min-h-screen bg-slate-950 p-6 text-rose-200">
          <div className="mx-auto max-w-2xl rounded-xl border border-rose-500/40 bg-rose-950/30 p-5">
            <h2 className="text-base font-semibold text-white">Dashboard Render Error</h2>
            <p className="mt-2 font-mono text-xs">{this.state.message}</p>
          </div>
        </div>
      );
    }
    return this.props.children;
  }
}