// Fictional sessions in weekend order. Both interfaces import this module directly.
export const days = ["Saturday", "Sunday"] as const;
export const topics = ["Print", "Clay", "Textiles"] as const;
export type Filters = {
  query?: string;
  day?: typeof days[number];
  topic?: typeof topics[number];
};

type Workshop = Required<Omit<Filters, "query">> & {
  id: string;
  title: string;
  time: string;
  minutes: number;
  summary: string;
  bring: string;
};

const sessions: readonly Workshop[] = [
  {
    id: "impressions", day: "Saturday", time: "9:00 AM", minutes: 90, topic: "Print",
    title: "Botanical prints",
    summary: "Arrange leaves on a gel plate, roll on ink and lift a set of three one-of-a-kind cards.",
    bring: "Bring a few fallen leaves or use the studio collection."
  },
  {
    id: "vessels", day: "Saturday", time: "11:00 AM", minutes: 120, topic: "Clay",
    title: "Pinch pot pairs",
    summary: "Turn two balls of clay into a nesting pair of small bowls. Add texture with thread and shells.",
    bring: "Wear clothes you can get muddy. Collect the fired pair the following weekend."
  },
  {
    id: "loom", day: "Saturday", time: "2:00 PM", minutes: 90, topic: "Textiles",
    title: "Pocket weaving",
    summary: "Thread a tiny cardboard loom and weave a striped bookmark from leftover cotton yarn.",
    bring: "Bring any favorite yarn scraps. The studio supplies looms and thread."
  },
  {
    id: "patches", day: "Sunday", time: "9:30 AM", minutes: 90, topic: "Textiles",
    title: "Visible mending",
    summary: "Use a running stitch and a bright patch to give a worn piece of denim a second life.",
    bring: "Bring clean denim to mend or practice on a sample square."
  },
  {
    id: "layers", day: "Sunday", time: "12:00 PM", minutes: 120, topic: "Print",
    title: "Two-color posters",
    summary: "Cut simple paper shapes and layer two inks to print a small edition of graphic posters.",
    bring: "Bring a short phrase to print. Paper, ink and stencils are provided."
  },
  {
    id: "tiles", day: "Sunday", time: "3:00 PM", minutes: 60, topic: "Clay",
    title: "Patterned tiles",
    summary: "Press a repeating pattern into a clay tile with carved stamps and finish it with colored slip.",
    bring: "Bring an apron. Pick up the fired tile the following weekend."
  }
];

export function findWorkshops({ query = "", day, topic }: Filters = {}) {
  const words = query.toLowerCase().trim().split(/\s+/).filter(Boolean);
  return sessions.filter(item => {
    if ((day && item.day !== day) || (topic && item.topic !== topic)) return false;
    const text = [item.title, item.summary, item.topic].join(" ").toLowerCase();
    return words.every(word => text.includes(word));
  });
}
