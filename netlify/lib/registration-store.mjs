// The store behind audition time slots. Netlify Blobs on the site; tests set
// globalThis.__REG_STORE__ to an in-memory store from registration-core.mjs.
export async function regStore() {
  if (globalThis.__REG_STORE__) return globalThis.__REG_STORE__;
  const { getStore } = await import("@netlify/blobs");
  return getStore({ name: "registrations", consistency: "strong" });
}
