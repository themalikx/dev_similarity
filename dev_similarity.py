# dev_similarity.py
import csv
import pandas as pd
import unicodedata
import string
from itertools import combinations
from Levenshtein import ratio as sim
import os
# additional imports
import re
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.decomposition import TruncatedSVD
from sklearn.preprocessing import normalize
from sklearn.metrics.pairwise import cosine_similarity
from pydriller import Repository

DIRECTORY_NAME = "malik_muhammad_qasim"
REPOSITORY_URL = "https://github.com/dotnet/aspnetcore"
t = 0.9

# This block of code take the repository, fetches all the commits,
# retrieves name and email of both the author and commiter and saves the unique
# pairs to csv
# If you provide a URL, it clones the repo, fetches the commits and then deletes it,
# so for a big project better clone the repo locally and provide filesystem path
def download_and_save_devs():
    
    # if not os.path.exists(DIRECTORY_NAME):
    #     os.makedirs(DIRECTORY_NAME)
    #     print(f"Created directory: {DIRECTORY_NAME}")

    # DEVS = set()
    # for commit in Repository(REPOSITORY_URL).traverse_commits():
    #     DEVS.add((commit.author.name, commit.author.email))
    #     DEVS.add((commit.committer.name, commit.committer.email))

    # DEVS = sorted(DEVS)

    # # Write to CSV
    # csv_path = os.path.join(DIRECTORY_NAME, "devs.csv")
    # with open(csv_path, 'w', newline='') as csvfile:
    #     writer = csv.writer(csvfile, delimiter=',', quotechar='"')
    #     writer.writerow(["name", "email"])
    #     writer.writerows(DEVS)
    
    # print(f"Saved devs to {csv_path}")

    return



# Function for pre-processing each name,email
def process(dev):
    name: str = dev[0]

    # Remove punctuation
    trans = name.maketrans("", "", string.punctuation)
    name = name.translate(trans)
    # Remove accents, diacritics
    name = unicodedata.normalize('NFKD', name)
    name = ''.join([c for c in name if not unicodedata.combining(c)])
    # Lowercase
    name = name.casefold()
    # Strip whitespace
    name = " ".join(name.split())

    # Attempt to split name into firstname, lastname by space
    parts = name.split(" ")
    # Expected case
    if len(parts) == 2:
        first, last = parts
    # If there is no space, firstname is full name, lastname empty
    elif len(parts) == 1:
        first, last = name, ""
    # If there is more than 1 space, firstname is until first space, rest is lastname
    else:
        first, last = parts[0], " ".join(parts[1:])

    # Take initials of firstname and lastname if they are long enough
    i_first = first[0] if len(first) > 1 else ""
    i_last = last[0] if len(last) > 1 else ""

    # Determine email prefix
    email: str = dev[1]
    prefix = email.split("@")[0]

    return name, first, last, i_first, i_last, email, prefix


# common prefix list
GENERIC_EMAIL_PREFIXES = {"me", "dev", "test", "info", "admin",
                          "mail", "contact", "git", "github", "asplab", "unknown"}


def valid_prefix(prefix):
    return len(prefix) >= 3 and prefix not in GENERIC_EMAIL_PREFIXES


def char_ngrams(s, n=3):
    s = re.sub(r"[^a-z0-9]", "", s.lower())
    return [s[i:i+n] for i in range(len(s) - n + 1)] if len(s) >= n else [s]

# convert email into tokens for LSA


def tokenize_email(email):
    email = email.lower().strip()
    if "@" not in email:
        return []

    prefix, domain = email.split("@", 1)

    # Split domain
    parts = domain.split(".")

    # Remove TLD (.com, .net, etc)
    if len(parts) > 1:
        parts = parts[:-1]

    # Only keep domain tokens if there are subdomains
    domain_tokens = parts if len(parts) > 1 else []

    # Tokenize prefix
    prefix_tokens = [
        t for t in re.split(r"[._\-+]", prefix)
        if len(t) > 1 and t not in GENERIC_EMAIL_PREFIXES
    ]

    # Add character n-grams for partial matching
    prefix_tokens.extend(char_ngrams(prefix))

    return prefix_tokens + domain_tokens

# create LSA document to compare


def make_doc(name, email):
    name_tokens = [t for t in re.split(
        r"[ ._\-+]", name.lower()) if len(t) > 1]
    email_tokens = tokenize_email(email)

    return " ".join(name_tokens * 3 + email_tokens)  # Weight names heavily

# checking the name and email simalirity using LSA


def lsa_similarity_email(name_a, email_a, name_b, email_b, n_components=2):
    doc_a = make_doc(name_a, email_a)
    doc_b = make_doc(name_b, email_b)

    vectorizer = TfidfVectorizer()
    tfidf = vectorizer.fit_transform([doc_a, doc_b])

    svd = TruncatedSVD(n_components=n_components, random_state=42)
    lsa = normalize(svd.fit_transform(tfidf))

    score = cosine_similarity(lsa[0:1], lsa[1:2])[0, 0]
    return float(score)


def compute_similarity(devs):
    # Compute similarity between all possible pairs
    SIMILARITY = []
    for dev_a, dev_b in combinations(devs, 2):
        # Pre-process both developers
        name_a, first_a, last_a, i_first_a, i_last_a, email_a, prefix_a = process(
            dev_a)
        name_b, first_b, last_b, i_first_b, i_last_b, email_b, prefix_b = process(
            dev_b)

        # Conditions of Bird heuristic
        lsa = c1 = c31 = c32 = 0.0
        # checking LSA score for short and similar names only
        if name_a == name_b and not valid_prefix(name_a):
            lsa = lsa_similarity_email(name_a, email_a, name_b, email_b)
            
        else:
            c1 = sim(name_a, name_b)
            c31 = sim(first_a, first_b)
            c32 = sim(last_a, last_b)
        # Enhanced email prefix logic
        if (email_a.casefold() == email_b.casefold()):
            c2 = 1.0
        elif valid_prefix(prefix_a) and valid_prefix(prefix_b):
            c2 = sim(prefix_a, prefix_b)
        else:
            c2 = 0.0

        swapped11 = sim(first_a, last_b)
        swapped12 = sim(first_b, last_a)

        c4 = c5 = c6 = c7 = False
        # Since lastname and initials can be empty, perform appropriate checks
        if i_first_a != "" and last_a != "":
            c4 = i_first_a in prefix_b and last_a in prefix_b
        if i_last_a != "":
            c5 = i_last_a in prefix_b and first_a in prefix_b
        if i_first_b != "" and last_b != "":
            c6 = i_first_b in prefix_a and last_b in prefix_a
        if i_last_b != "":
            c7 = i_last_b in prefix_a and first_b in prefix_a

        # Save similarity data for each conditions. Original names are saved
        SIMILARITY.append([dev_a[0], email_a, dev_b[0], email_b,
                           c1, c2, swapped11, swapped12, lsa,
                           c31, c32, c4, c5, c6, c7])

    # Save data on all pairs (might be too big -> comment out to avoid)
    cols = ["name_1", "email_1", "name_2", "email_2",
            "c1", "c2", "swapped11", "swapped12", "lsa",
            "c3.1", "c3.2", "c4", "c5", "c6", "c7"]
    df = pd.DataFrame(SIMILARITY, columns=cols)
    df.to_csv(os.path.join(DIRECTORY_NAME, "devs_similarity.csv"),
              index=False, header=True)

    # Set similarity threshold, check c1-c3 against the threshold

    print("Threshold:", t)
    df["c1_check"] = df["c1"] >= t
    df["c2_check"] = df["c2"] >= t
    df["c3_check"] = (df["c3.1"] >= t) & (df["c3.2"] >= t)
    df["swapped_check"] = (df["swapped11"] >= t) & (df["swapped12"] >= t)
    df["lsa_check"] = df["lsa"] >= t

    # Keep only rows where at least one condition is True

    df = df[df[["c1_check", "c2_check", "c3_check",
                "swapped_check", "lsa_check"]].any(axis=1)]

    return df


def main():
    
    download_and_save_devs()

    DEVS = []
    # Read csv file with name,dev columns
    with open(os.path.join(DIRECTORY_NAME, "devs.csv"), 'r', newline='') as csvfile:
        reader = csv.reader(csvfile, delimiter=',')
        for row in reader:
            DEVS.append(row)
    # First element is header, skip
    DEVS = DEVS[1:]

    df = compute_similarity(DEVS)

    # Omit "check" columns, save to csv
    df = df[["name_1", "email_1", "name_2", "email_2", "c1", "c2", "swapped11", "swapped12", "lsa",
            "c3.1", "c3.2"]]

    df.to_csv(os.path.join(DIRECTORY_NAME,
                           f"devs_similarity_t={t}.csv"), index=False, header=True)


if __name__ == "__main__":
    main()
