import { Check, Copy, GripVertical, RotateCcw } from "lucide-react";
import { useEffect, useRef, useState, type KeyboardEvent } from "react";
import { cn } from "./cn";
import type { Example, Recipe } from "./guide";
import { href } from "./route";

/** HTML that scripts/guide.py rendered from the repo's own markdown sources. */
export function Html({ html, className }: { html: string; className?: string }) {
  return <div className={cn("prose", className)} dangerouslySetInnerHTML={{ __html: html }} />;
}

/** Inline HTML from a one-line source field, such as a purpose: it takes its size from where it sits. */
export function InlineHtml({ html, className }: { html: string; className?: string }) {
  return <span className={cn("inline-code", className)} dangerouslySetInnerHTML={{ __html: html }} />;
}

type CopyState = "idle" | "copied" | "failed";

async function writeClipboard(text: string): Promise<boolean> {
  try {
    await navigator.clipboard.writeText(text);
    return true;
  } catch {
    // Some browsers refuse the async clipboard on file:// pages; the legacy command still works there.
    const area = document.createElement("textarea");
    area.value = text;
    area.setAttribute("readonly", "");
    area.style.position = "fixed";
    area.style.opacity = "0";
    document.body.append(area);
    area.select();
    const ok = document.execCommand("copy");
    area.remove();
    return ok;
  }
}

function CopyButton({ text }: { text: string }) {
  const [state, setState] = useState<CopyState>("idle");
  const timer = useRef<number | undefined>(undefined);
  useEffect(() => () => window.clearTimeout(timer.current), []);

  async function copy() {
    const ok = await writeClipboard(text);
    setState(ok ? "copied" : "failed");
    window.clearTimeout(timer.current);
    timer.current = window.setTimeout(() => setState("idle"), ok ? 1600 : 4000);
  }

  const label = { idle: "Copy", copied: "Copied", failed: "Select the text to copy" }[state];
  return (
    <>
      <button
        type="button"
        onClick={copy}
        aria-label={state === "idle" ? `Copy: ${text}` : label}
        className="inline-flex h-8 shrink-0 items-center gap-1.5 rounded-md px-2 text-[0.8125rem] text-term-ink/60 transition-colors duration-150 hover:bg-white/10 hover:text-term-ink"
      >
        {state === "copied" ? <Check className="size-4" aria-hidden="true" /> : <Copy className="size-4" aria-hidden="true" />}
        <span className={cn(state === "idle" && "sr-only")}>{label}</span>
      </button>
      <span className="sr-only" aria-live="polite">
        {state === "copied" ? "Prompt copied" : ""}
      </span>
    </>
  );
}

/** Prompts as they are typed into Claude Code, each with its own copy button. */
export function Prompts({ prompts, className }: { prompts: readonly string[]; className?: string }) {
  return (
    <div className={cn("overflow-hidden rounded-xl bg-term text-term-ink dark:ring-1 dark:ring-rule", className)}>
      <p className="border-b border-white/10 px-4 py-2.5 text-[0.8125rem] text-term-ink/60">Type in Claude Code</p>
      <ul className="divide-y divide-white/10">
        {prompts.map((p) => (
          <li key={p} className="flex items-start gap-3 py-2.5 pr-2.5 pl-4">
            <span aria-hidden="true" className="pt-1 font-mono text-[0.875rem] text-term-ink/40">
              ›
            </span>
            <code className="min-w-0 flex-1 py-1 font-mono text-[0.9375rem] leading-relaxed break-words select-all">
              {p}
            </code>
            <CopyButton text={p} />
          </li>
        ))}
      </ul>
    </div>
  );
}

function frameDoc(html: string): string {
  return `<!doctype html><html><head><meta charset="utf-8"><style>html,body{margin:0;height:100%}body{font:15px/1.5 system-ui,sans-serif;color:#1c1917;background:#fff;display:grid;place-items:center;padding:16px;box-sizing:border-box}</style></head><body>${html}</body></html>`;
}

function clamp(n: number): number {
  return Math.min(100, Math.max(0, n));
}

function SideTag({ side }: { side: "before" | "after" }) {
  return (
    <span
      aria-hidden="true"
      className={cn(
        "pointer-events-none absolute bottom-2 rounded bg-card/90 px-1.5 py-0.5 text-[0.75rem] text-muted shadow-card",
        side === "before" ? "left-2" : "right-2",
      )}
    >
      {side}
    </span>
  );
}

/** The before and after of a command, layered as live HTML with a divider the reader drags (or moves with the arrow
 * keys) to wipe from one to the other. The pages stay live on either side of the line. */
export function Compare({ example }: { example: Example }) {
  const [pos, setPos] = useState(50);
  const [take, setTake] = useState(0);
  const box = useRef<HTMLDivElement>(null);
  // While dragging, the examples ignore the pointer: an iframe would otherwise take the moves the divider needs.
  const [dragging, setDragging] = useState(false);

  function moveTo(clientX: number) {
    const r = box.current?.getBoundingClientRect();
    if (r && r.width > 0) setPos(clamp(((clientX - r.left) / r.width) * 100));
  }

  function onKey(e: KeyboardEvent<HTMLDivElement>) {
    const step = e.shiftKey ? 25 : 5;
    const next = { ArrowLeft: pos - step, ArrowRight: pos + step, Home: 0, End: 100 }[e.key];
    if (next === undefined) return;
    e.preventDefault();
    setPos(clamp(next));
  }

  const now = Math.round(pos);
  const snap = "rounded-md px-2.5 py-1 text-[0.8125rem] text-ink-2 transition-colors duration-150 hover:bg-well hover:text-ink";
  return (
    <figure className="overflow-hidden rounded-xl bg-card shadow-card">
      <div ref={box} className="relative bg-white" style={{ height: example.height }}>
        <iframe
          key={`b${take}`}
          sandbox=""
          title="Before"
          srcDoc={frameDoc(example.before)}
          className={cn("absolute inset-0 block size-full", dragging && "pointer-events-none")}
          style={{ clipPath: `inset(0 ${100 - pos}% 0 0)` }}
        />
        <iframe
          key={`a${take}`}
          sandbox=""
          title="After"
          srcDoc={frameDoc(example.after)}
          className={cn("absolute inset-0 block size-full", dragging && "pointer-events-none")}
          style={{ clipPath: `inset(0 0 0 ${pos}%)` }}
        />
        <SideTag side="before" />
        <SideTag side="after" />
        <div
          role="slider"
          tabIndex={0}
          aria-label="Divider between before and after"
          aria-valuemin={0}
          aria-valuemax={100}
          aria-valuenow={now}
          aria-valuetext={`${now}% before, ${100 - now}% after`}
          onKeyDown={onKey}
          onPointerDown={(e) => {
            e.currentTarget.setPointerCapture(e.pointerId);
            setDragging(true);
          }}
          onPointerMove={(e) => dragging && moveTo(e.clientX)}
          onPointerUp={() => setDragging(false)}
          onPointerCancel={() => setDragging(false)}
          className="group absolute inset-y-0 w-8 -translate-x-1/2 cursor-ew-resize touch-none outline-none"
          style={{ left: `${pos}%` }}
        >
          <span aria-hidden="true" className="absolute inset-y-0 left-1/2 w-0.5 -translate-x-1/2 bg-divider" />
          <span
            aria-hidden="true"
            className="absolute top-1/2 left-1/2 grid h-8 w-5 -translate-1/2 place-items-center rounded-md bg-divider text-white group-focus-visible:outline-2 group-focus-visible:outline-offset-2 group-focus-visible:outline-(--focus)"
          >
            <GripVertical className="size-3.5" />
          </span>
        </div>
      </div>
      <figcaption className="flex flex-wrap items-center gap-1 border-t border-rule px-3 py-2">
        <button type="button" onClick={() => setPos(100)} className={snap}>
          Before
        </button>
        <button type="button" onClick={() => setPos(50)} className={snap}>
          Split
        </button>
        <button type="button" onClick={() => setPos(0)} className={snap}>
          After
        </button>
        {example.animated && (
          <button type="button" onClick={() => setTake((t) => t + 1)} className={cn(snap, "inline-flex items-center gap-1.5")}>
            <RotateCcw className="size-3.5" aria-hidden="true" />
            Replay
          </button>
        )}
        <span className="ml-auto px-1 text-[0.8125rem] text-muted">Drag the line. The pages are live.</span>
      </figcaption>
    </figure>
  );
}

/** The virtual size a card's preview is drawn at before it is scaled to the card. */
const STAGE = { width: 440, height: 275 } as const;

/** A card's small, non-interactive preview: the before and after split down the middle, or the first prompt when the
 * command has no example. Hovering the card moves the split. */
function Stage({ recipe, pos }: { recipe: Recipe; pos: number }) {
  const box = useRef<HTMLSpanElement>(null);
  const [scale, setScale] = useState(0.5);
  useEffect(() => {
    const el = box.current;
    if (!el) return;
    const ro = new ResizeObserver(([entry]) => entry && setScale(entry.contentRect.width / STAGE.width));
    ro.observe(el);
    return () => ro.disconnect();
  }, []);

  const { example, prompts } = recipe.command;
  return (
    <span ref={box} className="relative block aspect-[8/5] overflow-hidden bg-well">
      {example ? (
        <>
          <span
            aria-hidden="true"
            className="absolute top-0 left-0 block origin-top-left"
            style={{ width: STAGE.width, height: STAGE.height, transform: `scale(${scale})` }}
          >
            {(["before", "after"] as const).map((side) => (
              <iframe
                key={side}
                sandbox=""
                tabIndex={-1}
                loading="lazy"
                title={side}
                srcDoc={frameDoc(example[side])}
                className="pointer-events-none absolute inset-0 block size-full bg-white"
                style={{ clipPath: side === "before" ? `inset(0 ${100 - pos}% 0 0)` : `inset(0 0 0 ${pos}%)` }}
              />
            ))}
          </span>
          <span aria-hidden="true" className="absolute inset-y-0 w-px bg-divider" style={{ left: `${pos}%` }} />
          <SideTag side="before" />
          <SideTag side="after" />
        </>
      ) : (
        <span aria-hidden="true" className="absolute inset-0 grid place-items-center p-5">
          <span className="block w-full max-w-[17rem] rounded-lg bg-card p-3.5 shadow-card">
            <span className="block text-[0.75rem] text-muted">Prompt</span>
            <span className="mt-1 line-clamp-3 block font-mono text-[0.8125rem] leading-snug text-ink">
              {prompts[0] ?? recipe.command.name}
            </span>
          </span>
        </span>
      )}
    </span>
  );
}

/** One command as a card: its preview, its name and what it does. The whole card is the link. */
export function CommandCard({ recipe, showSkill = false }: { recipe: Recipe; showSkill?: boolean }) {
  const [pos, setPos] = useState(50);
  const { skill, command } = recipe;
  return (
    <article
      className="group relative overflow-hidden rounded-lg bg-card shadow-card transition-shadow duration-200 ease-out hover:shadow-card-hover"
      onPointerMove={(e) => {
        if (!command.example) return;
        const r = e.currentTarget.getBoundingClientRect();
        setPos(clamp(((e.clientX - r.left) / r.width) * 100));
      }}
      onPointerLeave={() => setPos(50)}
    >
      <Stage recipe={recipe} pos={pos} />
      <div className="px-4 pt-3.5 pb-4">
        <h3 className="flex items-baseline justify-between gap-3">
          <a
            href={href.recipe(skill.name, command.name)}
            className="font-mono text-[1rem] font-medium text-ink no-underline after:absolute after:inset-0 after:content-[''] group-hover:underline"
          >
            {command.name}
          </a>
          {showSkill && <span className="text-[0.8125rem] text-muted">{skill.name}</span>}
        </h3>
        <InlineHtml html={command.purposeHtml} className="mt-1.5 block text-[0.9375rem] leading-snug text-ink-2" />
      </div>
    </article>
  );
}
