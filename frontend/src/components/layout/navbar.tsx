"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";

import { Brand } from "@/components/layout/brand";
import { site } from "@/config/site";

export function Navbar() {
  const pathname = usePathname().replace(/\/$/, "") || "/";

  return (
    <header className="site-header nav">
      <div className="wrap nav-layout">
        <a className="skip-link" href="#main">Skip to content</a>
        <Brand />
        <nav className="site-nav" aria-label="Main">
          {site.navigation.map(({ href, label }) => (
            <Link key={href} href={href} aria-current={pathname === href ? "page" : undefined}>
              {label}
            </Link>
          ))}
        </nav>
      </div>
    </header>
  );
}
