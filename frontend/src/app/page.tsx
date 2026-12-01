import Link from "next/link";

import { AnalysisPreview } from "@/components/home/analysis-preview";
import { ProjectGuide } from "@/components/home/project-guide";
import { Button } from "@/components/ui/button";

export default function HomePage() {
  return (
    <>
      <section className="hero" aria-labelledby="home-title" data-enter>
        <div className="wrap hero-layout split">
          <div className="hero-copy">
            <h1 id="home-title">Turn your food photos into <span>nutrition facts.</span></h1>
            <p>
              Discover what&apos;s on your plate. Upload a food photo, identify your meal with our
              custom-trained deep learning model, and explore its nutritional content.
            </p>
            <div className="hero-actions">
              <Button asChild size="lg" className="hero-cta">
                <Link href="/analyze">Analyze Your Food</Link>
              </Button>
              <Button asChild size="lg" variant="outline" className="hero-cta">
                <a href="#how-it-works">How It Works</a>
              </Button>
            </div>
          </div>
          <AnalysisPreview />
        </div>
      </section>
      <ProjectGuide />
    </>
  );
}
