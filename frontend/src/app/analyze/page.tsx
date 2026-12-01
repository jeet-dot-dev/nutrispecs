import type { Metadata } from "next";

import { Analyzer } from "@/components/analyzer/analyzer";

export const metadata: Metadata = {
  title: "Analyze Food",
  description: "Identify a food from a photo and estimate nutrition for a portion you weigh.",
};

export default function AnalyzePage() {
  return (
    <section className="interior-page analyzer-page" aria-labelledby="analyze-title" data-enter>
      <div className="wrap">
        <header className="page-intro analyzer-intro">
          <h1 id="analyze-title">Analyze Food</h1>
          <p>Upload a food photo, confirm the match, and enter your portion weight.</p>
        </header>
        <Analyzer />
      </div>
    </section>
  );
}
