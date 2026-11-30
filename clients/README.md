# Clients for the app team

| Folder | What |
| --- | --- |
| `dart/kundali_api/` | Typed Dart client for Flutter, generated from `openapi/openapi-v1.yaml` (do not edit). |
| `bruno/` | Bruno collection: every app operation in English and Hindi; environments `local` and `staging`. |
| `openapi-v1.client-3.0.yaml` | OpenAPI 3.0 copy the SDK is generated from (internal operations removed). |

Regenerate after any spec change (Docker needed, nothing installed on the host):

```bash
uv run python scripts/export_openapi.py
uv run python scripts/generate_sdk.py --check   # Dart SDK + dart analyze
uv run python scripts/export_bruno.py
```

## Using the Dart SDK in the Flutter app

```yaml
# pubspec.yaml of the app (path or git dependency on this folder)
dependencies:
  kundali_api:
    path: ../kundali-engine/clients/dart/kundali_api
```

```dart
import 'package:kundali_api/api.dart';

final auth = HttpBearerAuth()..accessToken = () => accessToken;  // from AuthApi.login / refresh
final client = ApiClient(basePath: 'https://api.staging.example', authentication: auth)
  ..addDefaultHeader('Accept-Language', 'hi');

final me = await AccountApi(client).getMe();
final profile = await ProfilesApi(client).createProfile(ProfileIn(
  name: 'Asha Verma',
  relation: Relation.self,
  birth: BirthDetails(
    date: DateTime(1990, 5, 15),
    time: '10:30:00',
    timeAccuracy: BirthTimeAccuracy.exact,
    place: BirthPlace(name: 'Lucknow', latitude: 26.8467, longitude: 80.9462,
        timezone: 'Asia/Kolkata', geonameId: 1264733, region: 'IN.36'),
  ),
));
final horoscope = await HoroscopeApi(client)
    .getPersonalHoroscope(profile!.data.id, period: HoroscopePeriod.daily);
```

Errors throw `ApiException` with the problem+json body in `message`: parse it
and branch on `code` (see `docs/API.md` §5). Sign-in, onboarding, caching and
privacy duties: `docs/API.md`.
