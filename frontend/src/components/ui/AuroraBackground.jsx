import { motion } from "motion/react";

export default function AuroraBackground() {
  return (
    <div
      aria-hidden="true"
      className="pointer-events-none absolute inset-0 overflow-hidden"
    >
      {/* Purple aurora */}
      <motion.div
        className="absolute rounded-full"
        style={{
          width: "650px",
          height: "650px",
          background: "#7c3aed",
          filter: "blur(150px)",
          opacity: 0.18,
          top: "-250px",
          left: "-150px",
        }}
        animate={{
          x: [0, 150, 0],
          y: [0, 80, 0],
        }}
        transition={{
          duration: 18,
          repeat: Infinity,
          ease: "easeInOut",
        }}
      />

      {/* Cyan aurora */}
      <motion.div
        className="absolute rounded-full"
        style={{
          width: "550px",
          height: "550px",
          background: "#0891b2",
          filter: "blur(150px)",
          opacity: 0.15,
          top: "50px",
          right: "-200px",
        }}
        animate={{
          x: [0, -120, 0],
          y: [0, 100, 0],
        }}
        transition={{
          duration: 22,
          repeat: Infinity,
          ease: "easeInOut",
        }}
      />

      {/* Background grid */}
      <div
        className="absolute inset-0"
        style={{
          backgroundImage: `
            linear-gradient(rgba(255,255,255,0.025) 1px, transparent 1px),
            linear-gradient(90deg, rgba(255,255,255,0.025) 1px, transparent 1px)
          `,
          backgroundSize: "60px 60px",
          maskImage:
            "linear-gradient(to bottom, black, transparent)",
        }}
      />
    </div>
  );
}