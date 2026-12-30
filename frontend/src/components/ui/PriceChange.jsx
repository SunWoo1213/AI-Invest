const DIRECTION_CLASS = {
  rise: "text-rise",
  fall: "text-fall",
  flat: "text-flat",
};

export default function PriceChange({ as = "span", direction = "flat", className = "", children }) {
  const Tag = as;
  return (
    <Tag className={`whitespace-nowrap tabular-nums ${DIRECTION_CLASS[direction] || DIRECTION_CLASS.flat} ${className}`.trim()}>
      {children}
    </Tag>
  );
}
