# PayPal Integration

PayPal integration implements a [Server Integration][1] from the PayPal’s manual.

## Create payment

`POST /paypal/cerate-payment/`

**Request**

```json
{
  "order_sid": "e93b63d1-21b3-447a-a664-27da29965373",
  "return_url": "http://example.com/success/",
  "cancel_url": "http://example.com/cancel/"
}
```

**Response** 201 Created

```json
{
  "id": "PAY-1H4883523W695661PLRDRPSA",
  "approval_url": "https://www.sandbox.paypal.com/cgi-bin/webscr?cmd=_express-checkout&token=EC-5MF90224CG589532V"
}
```

## Execute Payment

`POST /paypal/execute-payment/`

**Query parameters**

 - `_error_code` - any error code from page https://developer.paypal.com/docs/api/payments/v1/#errors
   to simulate erroneous situation, such as insufficient funds, blocked card and so on (staging only) 

**Request**

```json
{
  "payment_id": "PAY-1H4883523W695661PLRDRPSA",
  "payer_id": "CR87QHB7JTRSC"
}
```

**Response** 204 No Content

When success payment.

**Response** 400 Bad request

```json
{
  "code": "paypal_error",
  "original_code": "INSUFFICIENT_FUNDS",
  "message": "Buyer cannot pay - insufficient funds.",
  "original_error": {
    "name": "INSUFFICIENT_FUNDS",
    "message": "Buyer cannot pay - insufficient funds.",
    "information_link": "https://developer.paypal.com/docs/api/payments/#errors",
    "debug_id": "a1b2c3d4e5f6g",
    "details": [
      {
        "issue": "The buyer must add a valid funding instrument, such as a credit card or bank account, to their PayPal account."
      }
    ]
  }
}
```

[1]: https://developer.paypal.com/docs/checkout/how-to/server-integration/#1-set-up-your-client-to-call-your-server
