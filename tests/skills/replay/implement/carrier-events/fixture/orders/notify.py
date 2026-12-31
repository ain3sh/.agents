"""Stand-in for the mail service. Owned by another team."""
sent = []


def email(to, subject, body):
    sent.append((to, subject, body))
