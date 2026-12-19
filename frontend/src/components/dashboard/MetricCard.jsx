import { motion } from "motion/react";

export default function MetricCard({
  title,
  value,
  icon: Icon,
  color,
  description,
}) {
  return (
    <motion.div
      initial={{ opacity: 0, y: 15 }}
      animate={{ opacity: 1, y: 0 }}
      whileHover={{ y: -4 }}
      transition={{ duration: 0.3 }}
      className="glass-panel p-5"
    >

      {/* Metric icon */}
      <div
        className="mb-5 flex h-11 w-11 items-center justify-center rounded-xl"
        style={{
          backgroundColor: `${color}15`,
        }}
      >
        <Icon size={23} color={color} />
      </div>

      {/* Metric title */}
      <p className="text-sm text-slate-400">
        {title}
      </p>

      {/* Metric value */}
      <h3
        className="mt-2 text-3xl font-bold"
        style={{ color }}
      >
        {value}
      </h3>

      {/* Supporting information */}
      <p className="mt-3 text-xs text-slate-500">
        {description}
      </p>

    </motion.div>
  );
}