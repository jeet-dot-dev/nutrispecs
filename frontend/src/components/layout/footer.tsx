import { Brand } from "@/components/layout/brand";
import { site } from "@/config/site";

export function Footer() {
  return (
    <footer className="site-footer closing">
      <div className="wrap footer-layout">
        <Brand />
        <div className="footer-details">
          <p>Nutrition estimates vary by recipe and preparation.</p>
          {/* <p className="photo-credit">
            <a href={site.photoCredit.href}>{site.photoCredit.name} on Unsplash</a>
          </p> */}
        </div>
      </div>
    </footer>
  );
}
