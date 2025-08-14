import textwrap

import sqlparse
from django.db.models import Exists, OuterRef, Q
from django.test import TestCase

from .models import Alpha, Delta


class Test(TestCase):
    maxDiff = None

    def test_query_multiple_filters(self):
        queryset = (
            Alpha.objects.filter(
                bravos__charlie_bravos__charlie=9999,
            )
            .filter(
                Exists(
                    Delta.objects.filter(
                        bravos__id=OuterRef("bravos__charlie_bravos__bravo_id"),
                    )
                )
            )
            .values_list("pk")
        )

        actual_query = sqlparse.format(str(queryset.query), reindent=True)
        print(actual_query)

        expected_query = textwrap.dedent("""
            SELECT "test_filter_regression_alpha"."id"
            FROM "test_filter_regression_alpha"
            INNER JOIN "test_filter_regression_bravo_alphas" ON ("test_filter_regression_alpha"."id" = "test_filter_regression_bravo_alphas"."alpha_id")
            INNER JOIN "test_filter_regression_bravo" ON ("test_filter_regression_bravo_alphas"."bravo_id" = "test_filter_regression_bravo"."id")
            INNER JOIN "test_filter_regression_charliebravo" ON ("test_filter_regression_bravo"."id" = "test_filter_regression_charliebravo"."bravo_id")
            WHERE ("test_filter_regression_charliebravo"."charlie_id" = 9999
                   AND EXISTS
                     (SELECT 1 AS "a"
                      FROM "test_filter_regression_delta" U0
                      INNER JOIN "test_filter_regression_delta_bravos" U1 ON (U0."id" = U1."delta_id")
                      WHERE U1."bravo_id" = ("test_filter_regression_charliebravo"."bravo_id")
                      LIMIT 1))
            """).strip()

        self.assertEqual(
            expected_query,
            actual_query
        )

    def test_query_single_filter(self):
        queryset = (
            Alpha.objects
            .filter(
                Q(bravos__charlie_bravos__charlie=9999)
                &
                Exists(
                    Delta.objects.filter(
                        bravos__id=OuterRef("bravos__charlie_bravos__bravo_id"),
                    )
                )
            )
            .values_list("pk")
        )

        actual_query = sqlparse.format(str(queryset.query), reindent=True)
        print(actual_query)

        expected_query = textwrap.dedent("""
            SELECT "test_filter_regression_alpha"."id"
            FROM "test_filter_regression_alpha"
            INNER JOIN "test_filter_regression_bravo_alphas" ON ("test_filter_regression_alpha"."id" = "test_filter_regression_bravo_alphas"."alpha_id")
            INNER JOIN "test_filter_regression_bravo" ON ("test_filter_regression_bravo_alphas"."bravo_id" = "test_filter_regression_bravo"."id")
            INNER JOIN "test_filter_regression_charliebravo" ON ("test_filter_regression_bravo"."id" = "test_filter_regression_charliebravo"."bravo_id")
            WHERE ("test_filter_regression_charliebravo"."charlie_id" = 9999
                   AND EXISTS
                     (SELECT 1 AS "a"
                      FROM "test_filter_regression_delta" U0
                      INNER JOIN "test_filter_regression_delta_bravos" U1 ON (U0."id" = U1."delta_id")
                      WHERE U1."bravo_id" = ("test_filter_regression_charliebravo"."bravo_id")
                      LIMIT 1))
            """).strip()

        self.assertEqual(
            expected_query,
            actual_query
        )

