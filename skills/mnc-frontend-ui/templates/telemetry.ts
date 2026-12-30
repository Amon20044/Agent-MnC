// MNC telemetry gate. Nothing is loaded or sent unless every answer is yes:
//   the env flag is exactly "true", the kill switch is readable and on, and the person has not said no.
// Edit EVENTS. It is the whole list of what may ever be sent. Never add names, contact details, record numbers,
// health details or free text: a field is a short list of words, a yes or no, or a number in a range.

type Field = readonly string[] | "yes-no" | { readonly min: number; readonly max: number };

export const EVENTS = {
  screen_opened: { screen: ["home", "orders", "settings"] },
  export_finished: { format: ["csv", "pdf"], ok: "yes-no", seconds: { min: 0, max: 600 } },
} as const satisfies Record<string, Record<string, Field>>;

type Value<F> = F extends readonly (infer Word)[] ? Word : F extends "yes-no" ? boolean : number;
export type EventName = keyof typeof EVENTS;
export type EventFields<N extends EventName> = { [K in keyof (typeof EVENTS)[N]]: Value<(typeof EVENTS)[N][K]> };

/** What a vendor's adapter offers. Turn off its automatic capture and mask everything inside the adapter. */
export interface Sender {
  send(name: string, fields: Record<string, string | number | boolean>): void;
  stop(): void;
}

export interface TelemetryOptions {
  /** The env value as it is, for example import.meta.env.VITE_TELEMETRY. Only "true" turns it on. */
  flag: string | undefined;
  /** Downloads the vendor's code. Called once, and only when everything says yes: () => import("./vendor"). */
  load: () => Promise<Sender>;
  /** A file on your own server: { "telemetry": true }. Change it to false and open pages stop by themselves. */
  switchUrl?: string;
  /** True when the person said no in the product. */
  refused?: () => boolean;
  checkEverySeconds?: number;
}

/** Keeps only fields on the list with allowed values. Returns undefined when anything is missing or different. */
export function allowed(name: string, fields: Record<string, unknown>): Record<string, string | number | boolean> | undefined {
  if (!Object.hasOwn(EVENTS, name)) return undefined;
  const shape: Record<string, Field> = EVENTS[name as EventName];
  if (Object.keys(fields).some((key) => !Object.hasOwn(shape, key))) return undefined;
  const clean: Record<string, string | number | boolean> = {};
  for (const [key, field] of Object.entries(shape)) {
    const value = fields[key];
    if (field === "yes-no" ? typeof value === "boolean" : "min" in field ? typeof value === "number" && value >= field.min && value <= field.max : typeof value === "string" && field.includes(value)) {
      clean[key] = value as string | number | boolean;
    } else return undefined;
  }
  return clean;
}

export function createTelemetry({ flag, load, switchUrl = "/switches.json", refused = () => false, checkEverySeconds = 60 }: TelemetryOptions) {
  let sender: Sender | undefined;
  let timer: ReturnType<typeof setInterval> | undefined;

  const personSaysNo = () => refused() || (navigator as { globalPrivacyControl?: boolean }).globalPrivacyControl === true;

  async function switchIsOn(): Promise<boolean> {
    try {
      const answer = await fetch(switchUrl, { cache: "no-store", credentials: "omit" });
      return answer.ok && (await answer.json())?.telemetry === true;
    } catch {
      return false; // not readable means off
    }
  }

  function stop() {
    if (timer) clearInterval(timer);
    timer = undefined;
    sender?.stop();
    sender = undefined;
  }

  return {
    async start() {
      if (flag !== "true" || sender || timer || personSaysNo() || !(await switchIsOn())) return;
      timer = setInterval(async () => { if (personSaysNo() || !(await switchIsOn())) stop(); }, checkEverySeconds * 1000);
      const loaded = await load().catch(() => undefined);
      if (!timer) loaded?.stop(); // stopped while loading
      else if (loaded) sender = loaded;
      else stop();
    },
    track<N extends EventName>(name: N, fields: EventFields<N>) {
      if (!sender || personSaysNo()) return;
      const clean = allowed(name, fields);
      if (clean) sender.send(name, clean);
    },
    stop,
  };
}
