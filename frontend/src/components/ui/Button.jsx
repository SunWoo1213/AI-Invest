import { buttonClass } from "./styles";

export default function Button({ variant = "primary", size = "md", className = "", type = "button", ...rest }) {
  return <button type={type} className={buttonClass({ variant, size, className })} {...rest} />;
}
