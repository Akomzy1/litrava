// Adapted from shadcn/ui's Radix button for the LitravaEnergies colour tokens.
import { Slot } from "@radix-ui/react-slot";
import { cva } from "class-variance-authority";
import { twMerge } from "tailwind-merge";
import type { ComponentProps } from "react";

const buttonVariants = cva(
  "inline-flex items-center justify-center gap-2 min-h-11 rounded-xl px-4 font-bold text-sm cursor-pointer disabled:cursor-wait disabled:opacity-70 focus-visible:outline-2 focus-visible:outline-offset-4",
  {
    variants: {
      variant: {
        default: "bg-[var(--le-lime)] text-[var(--le-navy)] border border-[var(--le-navy)] hover:bg-[#d7ff93]",
        outline: "bg-white text-[var(--le-navy)] border border-[var(--le-line)] hover:bg-[var(--le-paper)]",
      },
    },
    defaultVariants: { variant: "default" },
  },
);

export function Button({
  className, asChild = false, variant, ...props
}: ComponentProps<"button"> & { asChild?: boolean; variant?: "default" | "outline" }) {
  const Component = asChild ? Slot : "button";
  return <Component className={twMerge(buttonVariants({ variant }), className)} {...props} />;
}
