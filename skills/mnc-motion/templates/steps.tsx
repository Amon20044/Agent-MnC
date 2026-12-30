// MNC steps (React, needs `motion`). For sign-in, setup and other short flows. The new step slides in and can be used at
// once; Motion makes the leaving step inert. Focus moves to the new step, so the keyboard and screen readers follow.
import { useEffect, useRef, type ReactNode } from "react";
import { AnimatePresence, motion } from "motion/react";

export interface Step {
  id: string;
  title: string;
  content: ReactNode;
}

const SHIFT = 24;
const variants = {
  enter: (direction: number) => ({ x: direction * SHIFT, opacity: 0 }),
  here: { x: 0, opacity: 1 },
  leave: (direction: number) => ({ x: direction * -SHIFT, opacity: 0 }),
};

export function Steps({ steps, current }: { steps: readonly Step[]; /** The id of the step to show. */ current: string }) {
  const index = Math.max(0, steps.findIndex((step) => step.id === current));
  const last = useRef(index);
  const heading = useRef<HTMLHeadingElement>(null);
  const direction = index >= last.current ? 1 : -1;
  useEffect(() => {
    if (last.current === index) return;
    last.current = index;
    heading.current?.focus();
  }, [index]);

  const step = steps[index];
  if (!step) return null;
  return (
    <div style={{ position: "relative", overflow: "clip" }}>
      <AnimatePresence initial={false} mode="popLayout" custom={direction}>
        <motion.section key={step.id} aria-labelledby={`step-${step.id}`} custom={direction} variants={variants} initial="enter" animate="here" exit="leave" transition={{ duration: 0.22, ease: [0.22, 1, 0.36, 1] }}>
          <h2 id={`step-${step.id}`} ref={heading} tabIndex={-1}>{step.title}</h2>
          {step.content}
        </motion.section>
      </AnimatePresence>
    </div>
  );
}
