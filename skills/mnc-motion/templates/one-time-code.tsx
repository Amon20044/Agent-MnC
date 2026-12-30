// MNC one-time code entry (React, needs `motion` and `input-otp`). It is one real input drawn as boxes, so paste,
// the phone's code suggestion, screen readers and the keyboard all work. Style the parts through their data attributes:
// [data-code-box], [data-active], [data-code-caret], [data-code-error].
import { useId, useState } from "react";
import { OTPInput, REGEXP_ONLY_DIGITS } from "input-otp";
import { AnimatePresence, motion } from "motion/react";

export interface OneTimeCodeProps {
  length?: number;
  label?: string;
  /** Called once when the last digit is in. Return a message when the code is wrong, or nothing when it is right. */
  onComplete: (code: string) => Promise<string | undefined>;
}

export function OneTimeCode({ length = 6, label = "Code from the message", onComplete }: OneTimeCodeProps) {
  const id = useId();
  const [code, setCode] = useState("");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string>();

  async function check(full: string) {
    if (busy) return;
    setBusy(true);
    const problem = await onComplete(full).catch(() => "The code could not be checked. Try again.");
    setBusy(false);
    setError(problem);
    if (problem) setCode("");
  }

  return (
    <div>
      <label htmlFor={id}>{label}</label>
      <OTPInput
        id={id}
        value={code}
        onChange={(next) => { setCode(next); if (next) setError(undefined); }}
        onComplete={check}
        maxLength={length}
        pattern={REGEXP_ONLY_DIGITS}
        inputMode="numeric"
        autoComplete="one-time-code"
        aria-invalid={Boolean(error)}
        aria-describedby={`${id}-help`}
        render={({ slots }) => (
          <div aria-hidden="true" style={{ display: "flex", gap: 8 }}>
            {slots.map((slot, index) => (
              <div key={index} data-code-box="" data-active={slot.isActive ? "" : undefined} style={{ position: "relative", display: "grid", placeItems: "center", width: 44, height: 52, fontVariantNumeric: "tabular-nums" }}>
                <AnimatePresence initial={false} mode="popLayout">
                  {slot.char ? <motion.span key={slot.char} initial={{ y: 8, opacity: 0 }} animate={{ y: 0, opacity: 1 }} exit={{ opacity: 0 }} transition={{ duration: 0.14 }}>{slot.char}</motion.span> : null}
                </AnimatePresence>
                {slot.hasFakeCaret ? <span data-code-caret="" /> : null}
              </div>
            ))}
          </div>
        )}
      />
      <p id={`${id}-help`} role="status" data-code-error={error ? "" : undefined}>{busy ? "Checking the code" : error}</p>
    </div>
  );
}
