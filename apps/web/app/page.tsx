import { ArrowUpRight, FlaskConical, MapPin, LockKeyhole } from "lucide-react";
import Image from "next/image";
import Link from "next/link";
import logo from "../../../brand/logos/horizontal-lime.svg";
import lagoon from "../../../website/assets/lagos.webp";
import fleet from "../../../website/assets/fleet.webp";
import aviation from "../../../website/assets/aviation.webp";
import { Coverage } from "../components/coverage";
import { Status } from "../components/status";

const services = [
  { name: "Fleet reporting", stage: "Planned", image: fleet },
  { name: "Aviation fuel", stage: "Research", image: aviation },
];

export default function Home() {
  return (
    <>
      <a href="#overview" className="skip">Skip to pilot overview</a>
      <header>
        <div className="wrap masthead">
          <Image unoptimized src={logo} alt="LitravaEnergies" className="logo" priority />
          <span className="simulation"><FlaskConical size={17} aria-hidden="true" />Simulation</span>
        </div>
      </header>
      <main className="wrap" id="overview">
        <section className="hero" aria-labelledby="pilot">
          <Image unoptimized fill priority src={lagoon} alt="" />
          <div className="hero-copy">
            <p className="location"><MapPin size={17} aria-hidden="true" />Lagos State, Nigeria</p>
            <h1 id="pilot">Diesel <em>preview.</em></h1>
            <p>Explore local diesel coverage across Lagos State. Ordering and payments are disabled.</p>
            <Link className="access-link" href="/workspace">Sign in to the workspace <ArrowUpRight size={18} aria-hidden /></Link>
          </div>
        </section>
        <Coverage />
        <div className="panels">
          <Status />
          <section className="panel" aria-labelledby="services">
            <div className="panel-top"><h2 id="services">Future services</h2></div>
            <ul>
              {services.map(({ name, stage, image }) => (
                <li key={name}>
                  <button type="button" disabled className="service">
                    <Image unoptimized width={64} height={44} alt="" src={image} />
                    {name}
                    <span><LockKeyhole aria-hidden="true" size={14} />{stage}</span>
                  </button>
                </li>
              ))}
            </ul>
          </section>
        </div>
        <footer>
          <p>Independent suppliers set prices, invoice buyers and arrange delivery.</p>
          <a href="http://127.0.0.1:4500/">Explore the website <ArrowUpRight size={18} aria-hidden="true" /></a>
        </footer>
      </main>
    </>
  );
}
