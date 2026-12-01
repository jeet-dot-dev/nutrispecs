export const site = {
  name: "NutriSpecs",
  description: "Identify food from a photo and estimate nutrition for the portion you weigh.",
  navigation: [
    { href: "/", label: "Home" },
    { href: "/analyze", label: "Analyze" },
    { href: "/about", label: "About" },
  ],
  photoCredit: {
    name: "Pizza photo by Max Griss",
    href: "https://unsplash.com/photos/a-slice-of-pizza-with-cheese-and-basil-on-plate-Si3KnC_ILaw",
  },
} as const;
