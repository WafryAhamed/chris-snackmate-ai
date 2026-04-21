import { Message, Product } from '../types';

export const PRODUCTS: Record<string, Product> = {
  spicyChickenRice: {
    id: 'p1',
    name: 'Spicy Chicken Rice',
    emoji: '🍗',
    price: 3.5,
    spice: 3,
    tags: ['Spicy', 'Budget', 'Protein'],
    available: true
  },
  chiliGarlicNoodles: {
    id: 'p2',
    name: 'Chili Garlic Noodles',
    emoji: '🍜',
    price: 2.8,
    spice: 3,
    tags: ['Spicy', 'Budget'],
    available: true
  },
  hotSpicyFriedRice: {
    id: 'p3',
    name: 'Hot & Spicy Fried Rice',
    emoji: '🍚',
    price: 3.0,
    spice: 3,
    tags: ['Spicy', 'Budget'],
    available: true
  },
  veggieWrap: {
    id: 'p4',
    name: 'Veggie Wrap',
    emoji: '🌯',
    price: 4.2,
    spice: 1,
    tags: ['Vegan', 'Light'],
    available: true
  },
  tofuStirFry: {
    id: 'p5',
    name: 'Spicy Tofu Stir Fry',
    emoji: '🥡',
    price: 3.8,
    spice: 2,
    tags: ['Vegan', 'Spicy'],
    available: true
  },
  grilledChickenBowl: {
    id: 'p6',
    name: 'Grilled Chicken Bowl',
    emoji: '🥗',
    price: 6.5,
    spice: 1,
    tags: ['Healthy', 'Protein'],
    available: true
  },
  cheeseBurger: {
    id: 'p7',
    name: 'Cheese Burger Combo',
    emoji: '🍔',
    price: 7.9,
    spice: 0,
    tags: ['Filling', 'Dinner'],
    available: true
  },
  proteinBowl: {
    id: 'p8',
    name: 'Double Protein Bowl',
    emoji: '🥩',
    price: 8.4,
    spice: 1,
    tags: ['Protein', 'Healthy'],
    available: true
  },
  generic1: {
    id: 'g1',
    name: 'Classic Margherita Pizza',
    emoji: '🍕',
    price: 5.5,
    spice: 0,
    tags: ['Popular'],
    available: true
  },
  generic2: {
    id: 'g2',
    name: 'Crispy Chicken Tacos',
    emoji: '🌮',
    price: 4.9,
    spice: 2,
    tags: ['Popular'],
    available: true
  }
};

export interface CannedReply {
  text: string;
  products?: Product[];
  followUp?: string;
}

export function getReply(query: string): CannedReply {
  const q = query.toLowerCase();

  if (
  q.includes('spicy') && (
  q.includes('vegan') || q.includes('vegetarian')))
  {
    return {
      text: '🌶️🌱 Plant-based heat coming up! Try these:',
      products: [PRODUCTS.tofuStirFry, PRODUCTS.chiliGarlicNoodles],
      followUp: 'Want me to sort by spice level? 🔥'
    };
  }

  if (
  q.includes('spicy') ||
  q.includes('hot') ||
  q.includes('cheap') ||
  q.includes('budget'))
  {
    return {
      text: '🔥 Got you! Here are some spicy budget picks:',
      products: [
      PRODUCTS.spicyChickenRice,
      PRODUCTS.chiliGarlicNoodles,
      PRODUCTS.hotSpicyFriedRice],

      followUp: 'Want vegetarian spicy options too? 🌱'
    };
  }

  if (q.includes('vegan') || q.includes('vegetarian') || q.includes('plant')) {
    return {
      text: '🌱 Fresh plant-based picks for you:',
      products: [PRODUCTS.veggieWrap, PRODUCTS.tofuStirFry],
      followUp: 'Prefer something spicier or milder? 😋'
    };
  }

  if (q.includes('protein') || q.includes('gym') || q.includes('workout')) {
    return {
      text: '💪 High-protein fuel, locked in:',
      products: [PRODUCTS.proteinBowl, PRODUCTS.grilledChickenBowl],
      followUp: 'Want post-workout or pre-workout options? 🏋️'
    };
  }

  if (q.includes('dinner') || q.includes('meal') || q.includes('suggest')) {
    return {
      text: '🍽️ Here are some great dinner options:',
      products: [
      PRODUCTS.grilledChickenBowl,
      PRODUCTS.cheeseBurger,
      PRODUCTS.veggieWrap],

      followUp: 'What mood are you in today? 😄'
    };
  }

  if (q.includes('nut') || q.includes('allerg')) {
    return {
      text: '⚠️ I can check ingredients for you. Most of our spicy bowls are nut-free, but some sauces contain traces.',
      products: [PRODUCTS.veggieWrap, PRODUCTS.grilledChickenBowl],
      followUp: 'Which item should I check specifically? 🔍'
    };
  }

  return {
    text: "I couldn't find that exactly, but here are similar options you might love:",
    products: [PRODUCTS.generic1, PRODUCTS.generic2],
    followUp: 'Tell me a mood or flavor — spicy, light, filling? 🤔'
  };
}

export const INITIAL_MESSAGES: Message[] = [
{
  id: 'm1',
  role: 'bot',
  text: "👋 Hey! I'm Chris, your SnackMate food buddy. Hungry? Tell me your mood, budget, or craving — I'll find something tasty. 🍔🔥",
  timestamp: Date.now() - 60000
},
{
  id: 'm2',
  role: 'user',
  text: 'I want something spicy and cheap',
  timestamp: Date.now() - 40000
},
{
  id: 'm3',
  role: 'bot',
  text: '🔥 Got you! Here are some spicy budget picks:',
  products: [
  PRODUCTS.spicyChickenRice,
  PRODUCTS.chiliGarlicNoodles,
  PRODUCTS.hotSpicyFriedRice],

  followUp: 'Want vegetarian spicy options too? 🌱',
  timestamp: Date.now() - 20000
}];