//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//
// @dart=2.18

// ignore_for_file: unused_element, unused_import
// ignore_for_file: always_put_required_named_parameters_first
// ignore_for_file: constant_identifier_names
// ignore_for_file: lines_longer_than_80_chars

part of openapi.api;

class PlaceResult {
  /// Returns a new [PlaceResult] instance.
  PlaceResult({
    required this.geonameId,
    required this.name,
    required this.matchedName,
    required this.admin1,
    required this.countryCode,
    required this.country,
    this.region,
    required this.latitude,
    required this.longitude,
    required this.timezone,
    required this.population,
  });

  int geonameId;

  /// Display name in the requested language (English fallback)
  String name;

  /// The name or alias the query matched
  String matchedName;

  /// State / province in the requested language
  String? admin1;

  String countryCode;

  String country;

  /// GeoNames \"<country>.<admin1>\" code, e.g. IN.36 (Uttar Pradesh)
  String? region;

  num latitude;

  num longitude;

  /// IANA time zone (timezonefinder; GeoNames as fallback)
  String timezone;

  int population;

  @override
  bool operator ==(Object other) => identical(this, other) || other is PlaceResult &&
    other.geonameId == geonameId &&
    other.name == name &&
    other.matchedName == matchedName &&
    other.admin1 == admin1 &&
    other.countryCode == countryCode &&
    other.country == country &&
    other.region == region &&
    other.latitude == latitude &&
    other.longitude == longitude &&
    other.timezone == timezone &&
    other.population == population;

  @override
  int get hashCode =>
    // ignore: unnecessary_parenthesis
    (geonameId.hashCode) +
    (name.hashCode) +
    (matchedName.hashCode) +
    (admin1 == null ? 0 : admin1!.hashCode) +
    (countryCode.hashCode) +
    (country.hashCode) +
    (region == null ? 0 : region!.hashCode) +
    (latitude.hashCode) +
    (longitude.hashCode) +
    (timezone.hashCode) +
    (population.hashCode);

  @override
  String toString() => 'PlaceResult[geonameId=$geonameId, name=$name, matchedName=$matchedName, admin1=$admin1, countryCode=$countryCode, country=$country, region=$region, latitude=$latitude, longitude=$longitude, timezone=$timezone, population=$population]';

  Map<String, dynamic> toJson() {
    final json = <String, dynamic>{};
      json[r'geoname_id'] = this.geonameId;
      json[r'name'] = this.name;
      json[r'matched_name'] = this.matchedName;
    if (this.admin1 != null) {
      json[r'admin1'] = this.admin1;
    } else {
      json[r'admin1'] = null;
    }
      json[r'country_code'] = this.countryCode;
      json[r'country'] = this.country;
    if (this.region != null) {
      json[r'region'] = this.region;
    } else {
      json[r'region'] = null;
    }
      json[r'latitude'] = this.latitude;
      json[r'longitude'] = this.longitude;
      json[r'timezone'] = this.timezone;
      json[r'population'] = this.population;
    return json;
  }

  /// Returns a new [PlaceResult] instance and imports its values from
  /// [value] if it's a [Map], null otherwise.
  // ignore: prefer_constructors_over_static_methods
  static PlaceResult? fromJson(dynamic value) {
    if (value is Map) {
      final json = value.cast<String, dynamic>();

      // Ensure that the map contains the required keys.
      // Note 1: the values aren't checked for validity beyond being non-null.
      // Note 2: this code is stripped in release mode!
      assert(() {
        requiredKeys.forEach((key) {
          assert(json.containsKey(key), 'Required key "PlaceResult[$key]" is missing from JSON.');
          assert(json[key] != null, 'Required key "PlaceResult[$key]" has a null value in JSON.');
        });
        return true;
      }());

      return PlaceResult(
        geonameId: mapValueOfType<int>(json, r'geoname_id')!,
        name: mapValueOfType<String>(json, r'name')!,
        matchedName: mapValueOfType<String>(json, r'matched_name')!,
        admin1: mapValueOfType<String>(json, r'admin1'),
        countryCode: mapValueOfType<String>(json, r'country_code')!,
        country: mapValueOfType<String>(json, r'country')!,
        region: mapValueOfType<String>(json, r'region'),
        latitude: num.parse('${json[r'latitude']}'),
        longitude: num.parse('${json[r'longitude']}'),
        timezone: mapValueOfType<String>(json, r'timezone')!,
        population: mapValueOfType<int>(json, r'population')!,
      );
    }
    return null;
  }

  static List<PlaceResult> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <PlaceResult>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = PlaceResult.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }

  static Map<String, PlaceResult> mapFromJson(dynamic json) {
    final map = <String, PlaceResult>{};
    if (json is Map && json.isNotEmpty) {
      json = json.cast<String, dynamic>(); // ignore: parameter_assignments
      for (final entry in json.entries) {
        final value = PlaceResult.fromJson(entry.value);
        if (value != null) {
          map[entry.key] = value;
        }
      }
    }
    return map;
  }

  // maps a json object with a list of PlaceResult-objects as value to a dart map
  static Map<String, List<PlaceResult>> mapListFromJson(dynamic json, {bool growable = false,}) {
    final map = <String, List<PlaceResult>>{};
    if (json is Map && json.isNotEmpty) {
      // ignore: parameter_assignments
      json = json.cast<String, dynamic>();
      for (final entry in json.entries) {
        map[entry.key] = PlaceResult.listFromJson(entry.value, growable: growable,);
      }
    }
    return map;
  }

  /// The list of required keys that must be present in a JSON.
  static const requiredKeys = <String>{
    'geoname_id',
    'name',
    'matched_name',
    'admin1',
    'country_code',
    'country',
    'latitude',
    'longitude',
    'timezone',
    'population',
  };
}

