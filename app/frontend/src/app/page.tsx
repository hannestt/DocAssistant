import Navbar from "@/components/landing/Navbar";
import Hero from "@/components/landing/Hero";
import Solutions from "@/components/landing/Solutions";
import Footer from "@/components/landing/Footer";

export default function Home() {
  return (
    <>
      <Navbar />
      <main className="flex-1">
        <Hero />
        <Solutions />
      </main>
      <Footer />
    </>
  );
}
