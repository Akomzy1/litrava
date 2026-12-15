import Image from "next/image";
import Link from "next/link";
import { FlaskConical } from "lucide-react";
import logo from "../../../../brand/logos/horizontal-lime.svg";
import { Workspace } from "../../components/workspace";
import "./workspace.css";

export const dynamic = "force-dynamic";
export const metadata = {
  title: "Workspace · LitravaEnergies",
  robots: { index: false, follow: false },
};

export default function WorkspacePage() {
  return (
    <>
      <a className="skip" href="#workspace">
        Skip to workspace
      </a>
      <header>
        <div className="wrap masthead">
          <Link href="/" aria-label="LitravaEnergies home">
            <Image unoptimized src={logo} alt="" className="logo" priority />
          </Link>
          <span className="simulation">
            <FlaskConical size={17} aria-hidden />
            Simulation
          </span>
        </div>
      </header>
      <main id="workspace" className="wrap desk">
        <Workspace />
      </main>
    </>
  );
}
