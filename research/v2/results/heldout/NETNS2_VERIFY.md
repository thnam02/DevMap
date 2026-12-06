# The held-out namespace from packaging on (NETNS2), checked on the probe's suites

Written by `research/v2/netns_verify.py` (user, 2026-12-06). Each project's plain suite at its newest qualifying commit, run as the selection probe ran it, in `heldout_b1.py`'s NETNS2: loopback only, `localhost.` resolving as on the host (a bind-mounted hosts file), and a default route to a dummy device so that connections to unroutable addresses time out as on the host. One CPU, nice 19 (side lane), beside the main-slice lanes, so the seconds are not comparable with the probe's.

| Project | Tests (NETNS2) | Suite s (NETNS2) | Probe online / offline s | Tests whose outcome differs from the probe's online run | ... from its first offline run (NETNS) |
|---|---|---|---|---|---|
| urllib3 | 3047 (2433 passed, 0 failed, 0 errors, 614 skipped) | 57.8 s | 59.1 s / 55.7 s | **0** | 32 |
| packaging | 64207 (64204 passed, 0 failed, 0 errors, 3 skipped) | 39.8 s | 41.3 s / 40.9 s | **0** | 0 |
| s3transfer | 820 (682 passed, 0 failed, 57 errors, 81 skipped) | 63.9 s | 62.9 s / 35.0 s | **0** | 0 |
| fsspec | 3753 (3509 passed, 1 failed, 0 errors, 243 skipped) | 67.7 s | 60.3 s / 67.2 s | **1** | 0 |
| boto3 | 0 (0 passed, 0 failed, 0 errors, 0 skipped) | 1877.0 s | 2717.8 s / 566.0 s | **1627** | 1627 |

fsspec, differing from the online run:

- `fsspec.implementations.tests.test_reference::test_async_cat_file_ranges`: online passed, NETNS2 failure: fsspec.implementations.reference.ReferenceNotReachable: Reference "reference_time/0" failed to fetch target https://noaa-nwm-retro-v2-0-pds.s3.amazonaws.com/full_physics/2017/201704010000.CHRTOUT_DOMA

boto3, differing from the online run:

- `tests.functional.docs.test_cloudwatch.TestCloudWatchMetricPutActionOverrides::test_put_action_override_not_present_in_other_action`: online passed, NETNS2 absent
- `tests.functional.docs.test_cloudwatch.TestCloudWatchMetricPutActionOverrides::test_put_action_overrides`: online passed, NETNS2 absent
- `tests.functional.docs.test_dynamodb.TestDynamoDBCustomizations::test_batch_writer_is_documented`: online passed, NETNS2 absent
- `tests.functional.docs.test_dynamodb.TestDynamoDBCustomizations::test_conditions_is_documented`: online passed, NETNS2 absent
- `tests.functional.docs.test_dynamodb.TestDynamoDBCustomizations::test_document_interface_is_documented`: online passed, NETNS2 absent
- `tests.functional.docs.test_ec2.TestInstanceDeleteTags::test_delete_tags_method_is_documented`: online passed, NETNS2 absent
- `tests.functional.docs.test_s3.TestS3Customizations::test_file_transfer_methods_are_documented`: online passed, NETNS2 absent
- `tests.functional.docs.test_smoke::test_documentation[abuse-signal]`: online passed, NETNS2 absent
- `tests.functional.docs.test_smoke::test_documentation[accessanalyzer]`: online passed, NETNS2 absent
- `tests.functional.docs.test_smoke::test_documentation[account-access-runtime]`: online passed, NETNS2 absent
- `tests.functional.docs.test_smoke::test_documentation[account-access]`: online passed, NETNS2 absent
- `tests.functional.docs.test_smoke::test_documentation[account]`: online passed, NETNS2 absent
- `tests.functional.docs.test_smoke::test_documentation[acm-pca]`: online passed, NETNS2 absent
- `tests.functional.docs.test_smoke::test_documentation[acm]`: online passed, NETNS2 absent
- `tests.functional.docs.test_smoke::test_documentation[agent-discovery]`: online passed, NETNS2 absent
- `tests.functional.docs.test_smoke::test_documentation[agent-registry-control]`: online passed, NETNS2 absent
- `tests.functional.docs.test_smoke::test_documentation[agent-registry]`: online passed, NETNS2 absent
- `tests.functional.docs.test_smoke::test_documentation[aiops]`: online passed, NETNS2 absent
- `tests.functional.docs.test_smoke::test_documentation[amp]`: online passed, NETNS2 absent
- `tests.functional.docs.test_smoke::test_documentation[amplify]`: online passed, NETNS2 absent
- `tests.functional.docs.test_smoke::test_documentation[amplifybackend]`: online passed, NETNS2 absent
- `tests.functional.docs.test_smoke::test_documentation[amplifyuibuilder]`: online passed, NETNS2 absent
- `tests.functional.docs.test_smoke::test_documentation[apigateway]`: online passed, NETNS2 absent
- `tests.functional.docs.test_smoke::test_documentation[apigatewaymanagementapi]`: online passed, NETNS2 absent
- `tests.functional.docs.test_smoke::test_documentation[apigatewayv2]`: online passed, NETNS2 absent
- `tests.functional.docs.test_smoke::test_documentation[apiportal]`: online passed, NETNS2 absent
- `tests.functional.docs.test_smoke::test_documentation[appconfig]`: online passed, NETNS2 absent
- `tests.functional.docs.test_smoke::test_documentation[appconfigcloudextension]`: online passed, NETNS2 absent
- `tests.functional.docs.test_smoke::test_documentation[appconfigdata]`: online passed, NETNS2 absent
- `tests.functional.docs.test_smoke::test_documentation[appfabric]`: online passed, NETNS2 absent
- `tests.functional.docs.test_smoke::test_documentation[appflow]`: online passed, NETNS2 absent
- `tests.functional.docs.test_smoke::test_documentation[appintegrations]`: online passed, NETNS2 absent
- `tests.functional.docs.test_smoke::test_documentation[application-autoscaling]`: online passed, NETNS2 absent
- `tests.functional.docs.test_smoke::test_documentation[application-insights]`: online passed, NETNS2 absent
- `tests.functional.docs.test_smoke::test_documentation[application-signals]`: online passed, NETNS2 absent
- `tests.functional.docs.test_smoke::test_documentation[applicationcostprofiler]`: online passed, NETNS2 absent
- `tests.functional.docs.test_smoke::test_documentation[appmesh]`: online passed, NETNS2 absent
- `tests.functional.docs.test_smoke::test_documentation[appmonetization]`: online passed, NETNS2 absent
- `tests.functional.docs.test_smoke::test_documentation[apprunner]`: online passed, NETNS2 absent
- `tests.functional.docs.test_smoke::test_documentation[appstream]`: online passed, NETNS2 absent
