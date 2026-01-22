"""
Test suite to verify email template randomization
Ensures content is sufficiently varied to avoid spam filters
"""

import unittest
from collections import Counter
from templates_config import render_template, choose_template, TEMPLATES


class TestTemplateRandomization(unittest.TestCase):
    """Test that templates generate random and diverse content"""

    def test_single_template_generates_different_content(self):
        """Verify same template produces different output on multiple renders"""
        template = TEMPLATES[1]["subject"]
        name = "John"

        # Generate 50 variations
        results = [render_template(template, name) for _ in range(50)]

        # Count unique variations
        unique_results = set(results)
        unique_count = len(unique_results)

        print(f"\n[Stage 1 Subject] Generated {unique_count} unique variations out of 50 renders")
        print(f"Uniqueness rate: {unique_count/50*100:.1f}%")

        # At least 90% should be unique (high variation expected)
        self.assertGreater(unique_count, 45,
                          f"Only {unique_count}/50 unique variations - too low randomization")

    def test_body_template_randomization(self):
        """Test body template generates diverse content"""
        for stage in [1, 2]:
            with self.subTest(stage=stage):
                template = TEMPLATES[stage]["body"]
                name = "Jane"

                # Generate 100 variations
                results = [render_template(template, name) for _ in range(100)]
                unique_results = set(results)
                unique_count = len(unique_results)

                print(f"\n[Stage {stage} Body] Generated {unique_count} unique variations out of 100 renders")
                print(f"Uniqueness rate: {unique_count/100*100:.1f}%")

                # Body templates should have very high diversity (>98%)
                self.assertGreater(unique_count, 98,
                                  f"Stage {stage} body: only {unique_count}/100 unique - too low")

    def test_all_subject_lines_unique_batch(self):
        """Test that a batch of subject lines are mostly different"""
        for stage in [1, 2]:
            with self.subTest(stage=stage):
                template = TEMPLATES[stage]["subject"]
                names = ["Alice", "Bob", "Charlie", "David", "Emma"]

                subjects = []
                for name in names:
                    # Generate 10 variations per name
                    subjects.extend([render_template(template, name) for _ in range(10)])

                unique_subjects = len(set(subjects))
                total_subjects = len(subjects)

                print(f"\n[Stage {stage} Subject Batch] {unique_subjects}/{total_subjects} unique")
                print(f"Uniqueness rate: {unique_subjects/total_subjects*100:.1f}%")

                # At least 90% should be unique in a batch (high variation)
                self.assertGreater(unique_subjects, total_subjects * 0.90,
                                  f"Stage {stage}: Too many duplicate subjects in batch")

    def test_consecutive_emails_differ(self):
        """Ensure consecutive emails to different recipients are different"""
        names = ["Recipient1", "Recipient2", "Recipient3", "Recipient4", "Recipient5"]

        for stage in [1, 2]:
            with self.subTest(stage=stage):
                subject_template = TEMPLATES[stage]["subject"]
                body_template = TEMPLATES[stage]["body"]

                emails = []
                for name in names:
                    subject = render_template(subject_template, name)
                    body = render_template(body_template, name)
                    emails.append((subject, body))

                # Check that no two consecutive emails are identical
                for i in range(len(emails) - 1):
                    self.assertNotEqual(emails[i], emails[i + 1],
                                       f"Stage {stage}: Consecutive emails {i} and {i+1} are identical")

    def test_statistical_variation_analysis(self):
        """Analyze statistical distribution of variations"""
        template = TEMPLATES[1]["body"]
        name = "TestUser"

        # Generate large sample
        sample_size = 200
        results = [render_template(template, name) for _ in range(sample_size)]

        # Count frequency of each variation
        counter = Counter(results)
        unique_count = len(counter)
        most_common = counter.most_common(3)

        print(f"\n[Statistical Analysis] Sample size: {sample_size}")
        print(f"Unique variations: {unique_count}")
        print(f"Uniqueness rate: {unique_count/sample_size*100:.1f}%")
        print(f"Most common variations (top 3):")
        for text, count in most_common:
            print(f"  - Appeared {count} times ({count/sample_size*100:.1f}%): {text[:50]}...")

        # Most common variation should not exceed 1% frequency (very high diversity)
        max_frequency = most_common[0][1] / sample_size
        self.assertLess(max_frequency, 0.01,
                       f"Most common variation appears {max_frequency*100:.1f}% of time - too high")

    def test_spintax_all_options_reachable(self):
        """Verify all spintax options can be reached"""
        # Test a simple spintax pattern
        template = "{Hi|Hello|Hey} {name}"
        name = "User"

        results = [render_template(template, name) for _ in range(100)]

        # Check that all three greetings appear
        has_hi = any("Hi" in r for r in results)
        has_hello = any("Hello" in r for r in results)
        has_hey = any("Hey" in r for r in results)

        self.assertTrue(has_hi, "Option 'Hi' never appeared")
        self.assertTrue(has_hello, "Option 'Hello' never appeared")
        self.assertTrue(has_hey, "Option 'Hey' never appeared")

        print(f"\n[Spintax Options] All greeting options are reachable")

    def test_name_replacement_works(self):
        """Ensure {name} placeholder is properly replaced in body"""
        template = TEMPLATES[1]["body"]
        test_names = ["Alice", "Bob", "Charlie-Wu", "O'Brien", "José"]

        for name in test_names:
            with self.subTest(name=name):
                result = render_template(template, name)
                self.assertIn(name, result,
                             f"Name '{name}' not found in rendered template")
                self.assertNotIn("{name}", result,
                                f"Placeholder '{{name}}' not replaced for '{name}'")

    def test_no_leftover_spintax_markers(self):
        """Ensure all spintax markers are resolved"""
        for stage in [1, 2]:
            for field in ["subject", "body"]:
                with self.subTest(stage=stage, field=field):
                    template = TEMPLATES[stage][field]

                    # Generate multiple samples
                    results = [render_template(template, "TestUser") for _ in range(20)]

                    for result in results:
                        self.assertNotIn("{", result,
                                        f"Unresolved spintax marker '{{' in {field}")
                        self.assertNotIn("}", result,
                                        f"Unresolved spintax marker '}}' in {field}")

    def test_realistic_email_scenario(self):
        """Simulate sending emails to 10 recipients and check diversity"""
        recipients = [
            "Alice", "Bob", "Charlie", "David", "Emma",
            "Frank", "Grace", "Henry", "Iris", "Jack"
        ]

        emails_sent = []

        for recipient in recipients:
            # Simulate choosing template and rendering (like in main.py)
            seed, subject_tpl, body_tpl = choose_template()
            subject = render_template(subject_tpl, recipient)
            body = render_template(body_tpl, recipient)

            emails_sent.append({
                "recipient": recipient,
                "stage": seed,
                "subject": subject,
                "body": body,
                "full_email": subject + "\n" + body
            })

        # Check uniqueness of complete emails
        unique_emails = len(set(e["full_email"] for e in emails_sent))

        print(f"\n[Realistic Scenario] Sent {len(emails_sent)} emails")
        print(f"Unique complete emails: {unique_emails}/{len(emails_sent)}")

        # At least 80% should be completely unique
        self.assertGreater(unique_emails, len(emails_sent) * 0.8,
                          "Too many duplicate emails in realistic scenario")

        # Print sample emails
        print("\nSample emails generated:")
        for i, email in enumerate(emails_sent[:3]):
            print(f"\n--- Email {i+1} (Stage {email['stage']}) ---")
            print(f"To: {email['recipient']}")
            print(f"Subject: {email['subject']}")
            print(f"Body preview: {email['body'][:100]}...")

    def test_variation_seed_distribution(self):
        """Test that template stages (1/2) are chosen with reasonable distribution"""
        results = [choose_template()[0] for _ in range(300)]
        counter = Counter(results)

        print(f"\n[Template Selection Distribution]")
        for stage in [1, 2]:
            count = counter.get(stage, 0)
            percentage = count / len(results) * 100
            print(f"Stage {stage}: {count} times ({percentage:.1f}%)")

        # Each stage should appear at least 35% of the time (allowing for randomness)
        for stage in [1, 2]:
            self.assertGreater(counter[stage], len(results) * 0.35,
                              f"Stage {stage} selected too rarely")


def run_detailed_analysis():
    """Run additional analysis for visual inspection"""
    print("\n" + "="*70)
    print("DETAILED RANDOMIZATION ANALYSIS")
    print("="*70)

    # Show 10 examples from stage 1
    print("\n--- 10 Random Subject Lines (Stage 1) ---")
    template = TEMPLATES[1]["subject"]
    for i in range(10):
        result = render_template(template, "John")
        print(f"{i+1}. {result}")

    # Show 5 examples of full emails
    print("\n--- 5 Complete Email Examples (Random Stages) ---")
    for i in range(5):
        seed, subject_tpl, body_tpl = choose_template()
        subject = render_template(subject_tpl, "Jane Doe")
        body = render_template(body_tpl, "Jane Doe")
        print(f"\n[Example {i+1} - Stage {seed}]")
        print(f"Subject: {subject}")
        print(f"Body:\n{body}")
        print("-" * 50)


if __name__ == "__main__":
    # Run unit tests
    unittest.main(argv=[''], verbosity=2, exit=False)

    # Run detailed analysis
    run_detailed_analysis()
