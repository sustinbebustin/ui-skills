import { ArrowLeft, ArrowRight } from "lucide-react";
import { useState, type ReactNode } from "react";
import { Chapter } from "./chapter";
import { cn } from "./cn";
import { Guide, type Menu, type Recipe, type Skill } from "./guide";
import { CommandCard, Compare, Html, InlineHtml, Prompts } from "./parts";
import { href } from "./route";

/** The reading area beside the sidebar. */
function Page({ children, className }: { children: ReactNode; className?: string }) {
  return (
    <div className={cn("mx-auto w-full max-w-[76rem] px-5 pt-10 pb-16 sm:px-8 lg:px-12 lg:pt-14", className)}>
      {children}
      <Footer />
    </div>
  );
}

function Title({ children, mono = false }: { children: ReactNode; mono?: boolean }) {
  return (
    <h1
      tabIndex={-1}
      data-page-title=""
      className={cn(
        "text-[clamp(2.5rem,5vw,3.5rem)] leading-[1.05] font-semibold tracking-[-0.02em] text-balance break-words text-ink outline-none",
        mono && "font-mono font-medium tracking-[-0.03em]",
      )}
    >
      {children}
    </h1>
  );
}

function Crumb({ to, children }: { to: string; children: ReactNode }) {
  return (
    <a href={to} className="mb-4 inline-flex items-center gap-1.5 text-[0.875rem] text-muted no-underline hover:text-ink">
      <ArrowLeft className="size-3.5" aria-hidden="true" />
      {children}
    </a>
  );
}

function Lead({ children }: { children: ReactNode }) {
  return <p className="mt-4 max-w-[38rem] text-[1.1875rem] leading-[1.6] text-ink-2">{children}</p>;
}

function H2({ id, children, className }: { id?: string; children: ReactNode; className?: string }) {
  return (
    <h2 id={id} className={cn("text-[1.625rem] leading-tight font-semibold tracking-[-0.01em] text-ink", className)}>
      {children}
    </h2>
  );
}

/** Commands as cards, the ones with a before and after first so the grid opens on pictures; otherwise sidebar order. */
function Grid({ recipes, showSkill }: { recipes: readonly Recipe[]; showSkill: boolean }) {
  const shownFirst = [...recipes.filter((r) => r.command.example), ...recipes.filter((r) => !r.command.example)];
  return (
    <ul className="grid gap-4 sm:grid-cols-2 xl:grid-cols-3 2xl:grid-cols-4">
      {shownFirst.map((r) => (
        <li key={`${r.skill.name}/${r.command.name}`}>
          <CommandCard recipe={r} showSkill={showSkill} />
        </li>
      ))}
    </ul>
  );
}

const allRecipes = Guide.recipes();
const shownCount = allRecipes.filter((r) => r.command.example).length;

export function Home() {
  const [filter, setFilter] = useState<string>("all");
  const recipes = filter === "all" ? allRecipes : allRecipes.filter((r) => r.skill.name === filter);
  const chips = [
    { id: "all", label: "All", count: allRecipes.length },
    ...Guide.data.skills.map((s) => ({ id: s.name, label: Chapter.of(s.name).title, count: s.commands.length })),
  ];
  return (
    <Page>
      <Title>See what every command does</Title>
      <Lead>
        Every command in the ui plugin, the prompt that runs it, and for {shownCount} of the {allRecipes.length} a
        before and after you can try. Pick the change you want and open its page.
      </Lead>

      <section aria-labelledby="ask" className="mt-10 rounded-xl bg-well/70 p-6 lg:p-8">
        <H2 id="ask" className="text-[1.25rem]">
          How to ask
        </H2>
        {/* From xl the prose runs on the left and the example prompts sit beside it. */}
        <Html
          html={Guide.data.start}
          className="mt-3 text-[1rem] text-ink-2 xl:grid xl:grid-cols-[minmax(0,1fr)_minmax(0,1.1fr)] xl:gap-x-10 xl:[&>p]:col-start-1 xl:[&>p+p]:mt-3 xl:[&>pre]:col-start-2 xl:[&>pre]:row-span-2 xl:[&>pre]:row-start-1 xl:[&>pre]:mt-0 xl:[&>pre]:self-start"
        />
      </section>

      {Guide.data.startSections.map((s) => (
        <section key={s.title} aria-label={s.title} className="mt-6 px-1">
          <h2 className="text-[1rem] font-semibold text-ink">{s.title}</h2>
          <Html html={s.html} className="mt-2 max-w-[52rem] text-[0.9375rem] text-ink-2" />
        </section>
      ))}

      <section aria-labelledby="pick" className="mt-14">
        <div className="mb-5 flex flex-wrap items-center justify-between gap-4">
          <H2 id="pick">Pick a change</H2>
          <div role="group" aria-label="Show commands from" className="flex flex-wrap gap-1 rounded-xl bg-well p-1">
            {chips.map((c) => (
              <button
                key={c.id}
                type="button"
                aria-pressed={filter === c.id}
                onClick={() => setFilter(c.id)}
                className="rounded-lg px-3 py-1.5 text-[0.875rem] text-ink-2 transition-colors duration-150 hover:text-ink aria-pressed:bg-card aria-pressed:text-ink aria-pressed:shadow-card"
              >
                {c.label} <span className="tabular-nums">{c.count}</span>
              </button>
            ))}
          </div>
        </div>
        <Grid recipes={recipes} showSkill={filter === "all"} />
      </section>
    </Page>
  );
}

export function SkillPage({ skill }: { skill: Skill }) {
  const shown = skill.commands.filter((c) => c.example).length;
  return (
    <Page>
      <Crumb to={href.home}>All commands</Crumb>
      <Title>{Chapter.of(skill.name).title}</Title>
      <Html html={skill.intro} className="mt-4 max-w-[42rem] text-[1.125rem] text-ink-2" />
      <p className="mt-4 text-[0.9375rem] text-muted">
        {skill.commands.length} commands{shown > 0 && `, ${shown} with a before and after`}. Run one with{" "}
        <code className="rounded bg-well px-1.5 py-0.5 font-mono text-[0.8125rem] text-ink">
          /ui:{skill.name} &lt;command&gt;
        </code>{" "}
        or through <code className="rounded bg-well px-1.5 py-0.5 font-mono text-[0.8125rem] text-ink">/ui:design</code>.
      </p>
      <div className="mt-10">
        <Grid recipes={skill.commands.map((command) => ({ skill, command }))} showSkill={false} />
      </div>
    </Page>
  );
}

export function RecipePage({ recipe }: { recipe: Recipe }) {
  const { skill, command } = recipe;
  const { prev, next } = Guide.neighbours(recipe);
  const related = command.related.flatMap((r) => {
    const found = Guide.recipe(r.skill, r.command);
    return found ? [found] : [];
  });
  return (
    <Page>
      <div className={cn("grid items-center gap-x-12 gap-y-10", command.example && "xl:grid-cols-[minmax(0,1fr)_minmax(0,1.25fr)]")}>
        <header>
          <Crumb to={href.skill(skill.name)}>{Chapter.of(skill.name).title}</Crumb>
          <Title mono>{command.name}</Title>
          <p className="mt-4 max-w-[34rem] text-[1.1875rem] leading-[1.6] text-ink-2">
            <InlineHtml html={command.purposeHtml} />
          </p>
        </header>
        {command.example && <Compare example={command.example} />}
      </div>

      <div className="mt-14 max-w-[46rem]">
        <section aria-labelledby="try">
          <H2 id="try">Try it</H2>
          <Prompts prompts={command.prompts} className="mt-4" />
        </section>
        <Html html={command.body} className="mt-12" />
      </div>

      {related.length > 0 && (
        <section aria-labelledby="related" className="mt-14 border-t border-rule pt-8">
          <h2 id="related" className="text-[0.875rem] font-semibold text-ink">
            Related commands
          </h2>
          <ul className="mt-3 flex flex-wrap gap-2">
            {related.map((r) => (
              <li key={`${r.skill.name}/${r.command.name}`}>
                <a
                  href={href.recipe(r.skill.name, r.command.name)}
                  className="flex items-baseline gap-2 rounded-lg bg-card px-3 py-2 no-underline shadow-card hover:shadow-card-hover"
                >
                  <span className="font-mono text-[0.875rem] text-ink">{r.command.name}</span>
                  {r.skill.name !== skill.name && <span className="text-[0.8125rem] text-muted">{r.skill.name}</span>}
                </a>
              </li>
            ))}
          </ul>
        </section>
      )}

      <PrevNext
        prev={prev && { to: href.recipe(prev.skill.name, prev.command.name), label: prev.command.name }}
        next={next && { to: href.recipe(next.skill.name, next.command.name), label: next.command.name }}
        mono
      />
    </Page>
  );
}

type Turn = { readonly to: string; readonly label: string };

function PrevNext({ prev, next, mono = false }: { prev: Turn | undefined; next: Turn | undefined; mono?: boolean }) {
  const card = "group block rounded-lg border border-rule px-4 py-3 no-underline hover:border-ink-2";
  return (
    <nav aria-label="Previous and next" className="mt-14 grid gap-3 sm:grid-cols-2">
      {prev ? (
        <a href={prev.to} className={card}>
          <span className="flex items-center gap-1.5 text-[0.8125rem] text-muted">
            <ArrowLeft className="size-3.5" aria-hidden="true" />
            Previous
          </span>
          <span className={cn("mt-0.5 block text-ink", mono ? "font-mono text-[0.9375rem]" : "font-medium")}>{prev.label}</span>
        </a>
      ) : (
        <span />
      )}
      {next && (
        <a href={next.to} className={cn(card, "text-right")}>
          <span className="flex items-center justify-end gap-1.5 text-[0.8125rem] text-muted">
            Next
            <ArrowRight className="size-3.5" aria-hidden="true" />
          </span>
          <span className={cn("mt-0.5 block text-ink", mono ? "font-mono text-[0.9375rem]" : "font-medium")}>{next.label}</span>
        </a>
      )}
    </nav>
  );
}

/** A menu's commands in order, as one line. */
function Chain({ menu }: { menu: Menu }) {
  return (
    <span className="flex flex-wrap items-center gap-x-1.5 gap-y-1 font-mono text-[0.8125rem] text-ink-2">
      {menu.steps.map((s, i) => (
        <span key={`${s.skill}/${s.command}`} className="inline-flex items-center gap-1.5">
          {i > 0 && <ArrowRight className="size-3 text-muted" aria-hidden="true" />}
          {s.command}
        </span>
      ))}
    </span>
  );
}

export function MenusPage() {
  return (
    <Page>
      <Title>Menus</Title>
      <Html html={Guide.data.menusIntro} className="mt-4 max-w-[40rem] text-[1.1875rem] text-ink-2" />
      <ul className="mt-10 grid gap-4 md:grid-cols-2">
        {Guide.data.menus.map((m) => (
          <li key={m.id}>
            <article className="group relative h-full rounded-lg bg-card p-5 shadow-card hover:shadow-card-hover">
              <h2 className="text-[1.125rem] font-semibold text-ink">
                <a href={href.menus(m.id)} className="no-underline after:absolute after:inset-0 after:content-[''] group-hover:underline">
                  {m.title}
                </a>
              </h2>
              <Html html={m.situation} className="mt-1.5 text-[0.9375rem] leading-snug text-ink-2" />
              <div className="mt-4 border-t border-rule pt-3">
                <Chain menu={m} />
              </div>
            </article>
          </li>
        ))}
      </ul>
    </Page>
  );
}

export function MenuPage({ menu }: { menu: Menu }) {
  const { prev, next } = Guide.menuNeighbours(menu);
  return (
    <Page>
      <Crumb to={href.menus()}>Menus</Crumb>
      <Title>{menu.title}</Title>
      <Html html={menu.situation} className="mt-4 max-w-[40rem] text-[1.1875rem] text-ink-2" />

      <div className="mt-12 max-w-[46rem]">
        {menu.prompts.length > 0 && (
          <section aria-labelledby="try" className="mb-12">
            <H2 id="try">Ask for the whole job</H2>
            <Prompts prompts={menu.prompts} className="mt-4" />
          </section>
        )}
        <section aria-labelledby="steps">
          <H2 id="steps">Or run it step by step</H2>
          <ol className="mt-5 space-y-3">
            {menu.steps.map((s, i) => (
              <li key={`${s.skill}/${s.command}`} className="grid grid-cols-[2rem_minmax(0,1fr)] gap-x-3 rounded-lg bg-card p-4 shadow-card">
                <span aria-hidden="true" className="grid size-7 place-items-center rounded-full bg-well text-[0.8125rem] font-semibold text-ink-2 tabular-nums">
                  {i + 1}
                </span>
                <div>
                  <p className="flex flex-wrap items-baseline gap-x-2">
                    <a href={href.recipe(s.skill, s.command)} className="font-mono text-[1rem] font-medium text-ink">
                      {s.command}
                    </a>
                    <span className="text-[0.8125rem] text-muted">{Chapter.of(s.skill).title}</span>
                  </p>
                  <p className="mt-1 text-[0.9375rem] leading-snug text-ink-2">
                    <InlineHtml html={s.note} />
                  </p>
                </div>
              </li>
            ))}
          </ol>
        </section>
      </div>

      <PrevNext
        prev={prev && { to: href.menus(prev.id), label: prev.title }}
        next={next && { to: href.menus(next.id), label: next.title }}
      />
    </Page>
  );
}

export function Missing({ hash }: { hash: string }) {
  return (
    <Page>
      <Title>Nothing here</Title>
      <Lead>
        Nothing lives at <code className="font-mono text-[0.85em]">{hash}</code>. The command may have been renamed or
        moved to another skill. Search for it with <kbd className="rounded border border-rule bg-well px-1.5 font-mono text-[0.85em]">/</kbd>{" "}
        or go back to <a href={href.home} className="text-ink">all commands</a>.
      </Lead>
    </Page>
  );
}

function Footer() {
  return (
    <footer className="mt-20 border-t border-rule pt-6 text-[0.875rem] text-muted">
      Built from the ui plugin&rsquo;s own command table, so every command here is one you can run. Works offline.
    </footer>
  );
}
