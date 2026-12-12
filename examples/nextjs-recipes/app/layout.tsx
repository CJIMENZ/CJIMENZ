import "./style.css";
export const metadata = { title: "Weekend workshops", description: "A fictional weekend of hands-on studio classes." };

export default function Layout({ children }: { children: React.ReactNode }) {
  return <html lang="en"><body>{children}</body></html>;
}
