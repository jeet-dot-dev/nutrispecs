import { Camera, ChartNoAxesColumn, ScanLine } from "lucide-react";
import Link from "next/link";

import { Button } from "@/components/ui/button";

const steps = [
  { icon: Camera, title: "Upload", description: "Capture or upload a food photograph." },
  { icon: ScanLine, title: "Identify", description: "Our custom CNN recognizes the food. Confirm the prediction and enter your portion." },
  { icon: ChartNoAxesColumn, title: "Discover", description: "View estimated calories, protein, carbohydrates and fats." },
];

// The exported test report and class manifest supply the first two figures.
const projectStats = [
  { value: "72.79%", label: "Test accuracy" },
  { value: "10", label: "Supported food categories" },
  { value: "0", label: "Third-party inference APIs" },
];

export function ProjectGuide() {
  return (
    <>
      <section id="how-it-works" className="home-section steps-section" aria-labelledby="workflow">
        <div className="wrap">
          <h2 id="workflow">From photo to nutrition in three simple steps.</h2>
          <ol className="workflow-list">
            {steps.map(({ icon: Icon, title, description }) => (
              <li key={title}>
                <span className="icon-tile"><Icon size={25} aria-hidden /></span>
                <h3>{title}</h3>
                <p>{description}</p>
              </li>
            ))}
          </ol>
        </div>
      </section>

      <section className="home-section intelligence-section" aria-labelledby="intelligence">
        <div className="wrap intelligence-layout">
          <div>
            <h2 id="intelligence">Powered by deep learning. Built from scratch.</h2>
            <p>
              NutriSpecs uses a custom convolutional neural network trained on labelled food images,
              combined with a local nutritional database to deliver portion-based nutritional estimates.
            </p>
            <Button asChild size="lg" className="hero-cta">
              <Link href="/analyze">Analyze Your Meal</Link>
            </Button>
          </div>
          <dl className="project-stats" aria-label="Project statistics">
            {projectStats.map(({ label, value }) => (
              <div key={label}>
                <dt>{label}</dt>
                <dd>{value}</dd>
              </div>
            ))}
          </dl>
        </div>
      </section>
    </>
  );
}
