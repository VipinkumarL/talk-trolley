import React from "react";

/** Keeps an unexpected React render error visible and actionable for demo judges. */
export default class AppErrorBoundary extends React.Component {
  constructor(props) {
    super(props);
    this.state = { hasError: false, message: "" };
  }

  static getDerivedStateFromError(error) {
    return { hasError: true, message: error?.message || "Unknown frontend error" };
  }

  componentDidCatch(error, info) {
    // The details are useful during local debugging; no user data is logged.
    console.error("TalkTrolley render error:", error, info);
  }

  render() {
    if (this.state.hasError) {
      return (
        <main className="app-error-screen" role="alert">
          <section className="app-error-card">
            <span className="app-error-mark">!</span>
            <p className="app-error-eyebrow">TALKTROLLEY</p>
            <h1>The app could not finish loading.</h1>
            <p>Refresh the page. If the problem continues, copy the technical detail below and share it with the project team.</p>
            <details>
              <summary>Technical detail</summary>
              <pre>{this.state.message}</pre>
            </details>
            <button type="button" onClick={() => window.location.reload()}>Reload application</button>
          </section>
        </main>
      );
    }
    return this.props.children;
  }
}
