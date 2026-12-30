// MNC rolling number (React, needs `motion`). Each digit rolls to its new value; screen readers get the plain number.
// A new value in the middle of a roll goes straight to the new target. With reduced motion the digits just change:
// <MotionConfig reducedMotion="user"> around the app does that.
import { motion } from "motion/react";

const DIGITS = ["0", "1", "2", "3", "4", "5", "6", "7", "8", "9"] as const;
const SPRING = { type: "spring", stiffness: 260, damping: 30, mass: 0.8 } as const;

function Digit({ value }: { value: number }) {
  return (
    <span style={{ display: "inline-block", height: "1em", overflow: "hidden", lineHeight: 1 }}>
      <motion.span style={{ display: "block" }} initial={false} animate={{ y: `${-value}em` }} transition={SPRING}>
        {DIGITS.map((digit) => <span key={digit} style={{ display: "block", height: "1em" }}>{digit}</span>)}
      </motion.span>
    </span>
  );
}

export interface RollingNumberProps {
  value: number;
  /** Any Intl.NumberFormat options: money, percent, compact. */
  format?: Intl.NumberFormatOptions;
  locale?: string;
  className?: string;
}

export function RollingNumber({ value, format, locale = "en-US", className }: RollingNumberProps) {
  const text = new Intl.NumberFormat(locale, format).format(value);
  const characters = [...text];
  return (
    <span className={className} style={{ fontVariantNumeric: "tabular-nums", whiteSpace: "nowrap" }}>
      <span style={{ position: "absolute", width: 1, height: 1, overflow: "hidden", clipPath: "inset(50%)" }}>{text}</span>
      <span aria-hidden="true" style={{ display: "inline-flex", lineHeight: 1 }}>
        {characters.map((character, index) => {
          const place = characters.length - index; // counted from the right, so the ones stay the ones when a digit is added
          return /\d/.test(character) ? <Digit key={place} value={Number(character)} /> : <span key={place}>{character}</span>;
        })}
      </span>
    </span>
  );
}
