# Orders

## Create order

`POST /orders/` places an order.

**Request**

```json
{
  "product": 1,
  "first_name": "John",
  "last_name": "Smith",
  "email": "john@example.com",
  "phone": "790012345678",
  "country": 85,
  "state": 1293,
  "city": "Tver",
  "address": "Tupoleva 12",
  "postal_code": "11122233",
  "shipping_instructions": ""
}
```

**Response** 201 Created

Returns the same object that has been sent.

## List countries

`GET /countries/` returns full list of countries.

**Response** 200 OK

```json
[
  {
    "id": 85,
    "name": "Afghanistan",
    "code": "AF"
  },
  {
    "id": 86,
    "name": "Åland Islands",
    "code": "AX"
  }
]
```

## List states

`GET /countries/<country_id>/states/` returns full list of states/regions in a country. 

**Response** 200 OK

```json
[
  {
    "id": 4050,
    "country": 267,
    "name": "Altai Krai",
    "code": "ALT"
  },
  {
    "id": 4051,
    "country": 267,
    "name": "Amur Oblast",
    "code": "AMU"
  }
]
```
