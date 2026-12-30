import { cardClass } from "./styles";

export default function Card({ as = "div", variant = "surface", borderClass, className = "", ...rest }) {
  const Tag = as;
  return <Tag className={cardClass({ variant, borderClass, className })} {...rest} />;
}
