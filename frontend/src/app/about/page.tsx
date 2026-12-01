import type { Metadata } from "next";
import { Camera, CircuitBoard, Database, Scale } from "lucide-react";

import { ModelResults } from "@/components/about/model-results";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";

export const metadata: Metadata = {
  title: "About",
  description: "Explore the NutriSpecs project objective, architecture and estimation limits.",
};

const architecture = [
  { icon: Camera, title: "Next.js frontend", description: "Select and preview a photo." },
  { icon: CircuitBoard, title: "FastAPI and PyTorch", description: "Preprocess the image and classify the food locally." },
  { icon: Scale, title: "Food and portion", description: "Confirm the category and enter the portion weight in grams." },
  { icon: Database, title: "SQLite and FastAPI", description: "Look up values per 100 grams and scale them to the portion." },
];

export default function AboutPage() {
  return (
    <section className="interior-page" aria-labelledby="about-title" data-enter>
      <div className="wrap">
        <header className="page-intro">
          <h1 id="about-title">About NutriSpecs</h1>
          <p>
            NutriSpecs is a college machine learning project exploring how a photograph of one food
            item and a manually measured portion can produce a nutritional estimate.
          </p>
        </header>

        <ModelResults />

        <section className="architecture" aria-labelledby="architecture-title">
          <h2 id="architecture-title">System architecture</h2>
          <ol className="architecture-list">
            {architecture.map(({ icon: Icon, title, description }) => (
              <li key={title}>
                <span className="icon-tile"><Icon size={22} aria-hidden /></span>
                <h3>{title}</h3>
                <p>{description}</p>
              </li>
            ))}
          </ol>
        </section>

        <div className="about-grid">
          <Card className="panel">
            <CardHeader><CardTitle><h2>How the model was trained</h2></CardTitle></CardHeader>
            <CardContent>
              <p>
                We trained a custom convolutional neural network from scratch on labelled food
                photos. Four convolutional blocks, pooling and a classification layer learn visual
                patterns for each category. The local backend runs the model and returns confidence
                scores for its suggestions. Confirm the food category before using the estimate.
              </p>
            </CardContent>
          </Card>
          <Card className="panel">
            <CardHeader><CardTitle><h2>What the estimate can tell you</h2></CardTitle></CardHeader>
            <CardContent>
              <p>
                You enter the portion weight manually. The calculation uses the chosen food
                category and a sourced SQLite record. Ingredients, preparation and portion
                measurement can all change the result. Missing nutrient information stays
                unavailable.
              </p>
            </CardContent>
          </Card>
        </div>
      </div>
    </section>
  );
}
