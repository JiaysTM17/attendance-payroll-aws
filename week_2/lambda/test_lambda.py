import json
import os
import unittest
from unittest.mock import MagicMock, patch

import lambda_function


class TestPayslipLambda(unittest.TestCase):
    def test_build_pdf_bytes_valid_header(self):
        with open(os.path.join(os.path.dirname(__file__), "test_event.json"), "r", encoding="utf-8") as f:
            payload = json.load(f)
        pdf_bytes = lambda_function.build_payslip_pdf_bytes(payload)
        self.assertTrue(pdf_bytes.startswith(b"%PDF-"))
        self.assertGreater(len(pdf_bytes), 800)

    @patch("lambda_function.boto3.client")
    def test_lambda_handler_uploads_s3_and_publishes_sns(self, mock_boto_client):
        mock_s3 = MagicMock()
        mock_sns = MagicMock()
        mock_boto_client.side_effect = lambda service, **kwargs: mock_s3 if service == "s3" else mock_sns

        with open(os.path.join(os.path.dirname(__file__), "test_event.json"), "r", encoding="utf-8") as f:
            payload = json.load(f)

        res = lambda_function.lambda_handler(payload, None)
        self.assertEqual(res["statusCode"], 200)
        self.assertEqual(res["s3_bucket"], "206520655652-attendance-payroll-payslips-us-east-1")
        self.assertEqual(res["s3_object_key"], "payslips/2026-12/NV002.pdf")
        self.assertTrue(res["sns_notified"])

        mock_s3.put_object.assert_called_once()
        put_kwargs = mock_s3.put_object.call_args.kwargs
        self.assertEqual(put_kwargs["ServerSideEncryption"], "aws:kms")
        self.assertEqual(put_kwargs["ContentType"], "application/pdf")
        mock_sns.publish.assert_called_once()


if __name__ == "__main__":
    unittest.main(verbosity=2)
