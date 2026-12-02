export function NotConnected() {
  return (
    <div className="notice" role="status">
      <strong>Not connected to a database yet.</strong> This copy of the site has no Supabase project configured, so
      nothing can be saved or shown. The maintainer sets <code>NEXT_PUBLIC_SUPABASE_URL</code> and{" "}
      <code>NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY</code> (see <code>community-lab/README.md</code>).
    </div>
  );
}
