// Secret and personal-data screening, ported from SECRET_PATTERNS in tools/dataset/validate_dataset.py.
// Clear secrets block a submission. Possible personal data does not block it; it is shown to the submitter and
// flagged for staff. A regex scan misses custom formats, so staff review stays in the loop.

export type Finding = { code: string; severity: "block" | "warn"; message: string };

const PATTERNS: { code: string; re: RegExp; severity: "block" | "warn"; message: string }[] = [
  { code: "secret_private_key", re: /-----BEGIN [A-Z ]*PRIVATE KEY-----/, severity: "block", message: "looks like a private key" },
  { code: "secret_aws_key", re: /\bAKIA[0-9A-Z]{16}\b/, severity: "block", message: "looks like an AWS access key" },
  { code: "secret_github_token", re: /\bgh[pousr]_[A-Za-z0-9]{30,}\b/, severity: "block", message: "looks like a GitHub token" },
  { code: "secret_slack_token", re: /\bxox[abprs]-[A-Za-z0-9-]{10,}\b/, severity: "block", message: "looks like a Slack token" },
  { code: "secret_api_key_prefix", re: /\bsk-[A-Za-z0-9_-]{20,}\b/, severity: "block", message: "looks like an API key" },
  {
    code: "secret_assignment",
    re: /\b(?:api[_-]?key|secret|password|passwd|token)\b\s*[:=]\s*['"]?[A-Za-z0-9/+_-]{16,}/i,
    severity: "block",
    message: "looks like a password, token or key assignment",
  },
  {
    code: "pii_email",
    re: /\b[A-Za-z0-9._%+-]+@(?!example\.(?:com|org|net)\b)[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b/,
    severity: "warn",
    message: "contains an email address",
  },
  {
    code: "pii_phone",
    re: /(?<!\d)(?:\+?\d{1,3}[ .-])?(?:\(\d{2,4}\)|\d{2,4})[ .-]\d{3,4}[ .-]\d{3,4}(?!\d)/,
    severity: "warn",
    message: "contains what looks like a phone number",
  },
  {
    code: "pii_ipv4",
    re: /\b(?:25[0-5]|2[0-4]\d|1?\d?\d)(?:\.(?:25[0-5]|2[0-4]\d|1?\d?\d)){3}\b/,
    severity: "warn",
    message: "contains an IP address",
  },
];

export function screenText(text: string): Finding[] {
  return PATTERNS.filter((p) => p.re.test(text)).map(({ code, severity, message }) => ({ code, severity, message }));
}
