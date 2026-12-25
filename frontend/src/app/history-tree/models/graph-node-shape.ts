/**
 * How a node is drawn: a version's dot, an automatic version's hollow dot, a save's small dot, a
 * run of saves as a stack (a "fold" ring above it once opened), the starting point as a diamond.
 */
export type GraphNodeShape = "dot" | "hollow-dot" | "small-dot" | "stack" | "fold" | "diamond";
