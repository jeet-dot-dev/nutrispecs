import Image from "next/image";
import Link from "next/link";

import { site } from "@/config/site";

export function Brand() {
  return (
    <Link href="/" className="brand">
      <Image src="/nutrispecs.svg" alt="" width={34} height={34} unoptimized />
      <span>{site.name}</span>
    </Link>
  );
}
