//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//
// @dart=2.18

// ignore_for_file: unused_element, unused_import
// ignore_for_file: always_put_required_named_parameters_first
// ignore_for_file: constant_identifier_names
// ignore_for_file: lines_longer_than_80_chars

part of openapi.api;

class BirthPlace {
  /// Returns a new [BirthPlace] instance.
  BirthPlace({
    this.geonameId,
    required this.name,
    required this.latitude,
    required this.longitude,
    required this.timezone,
    this.region,
  });

  /// GeoNames id when picked from search
  int? geonameId;

  String name;

  /// Minimum value: -90.0
  /// Maximum value: 90.0
  num latitude;

  /// Minimum value: -180.0
  /// Maximum value: 180.0
  num longitude;

  /// IANA time zone
  String timezone;

  /// GeoNames region from place search (e.g. \"IN.36\"); selects the lunar month system. If omitted, the nearest indexed place decides.
  String? region;

  @override
  bool operator ==(Object other) => identical(this, other) || other is BirthPlace &&
    other.geonameId == geonameId &&
    other.name == name &&
    other.latitude == latitude &&
    other.longitude == longitude &&
    other.timezone == timezone &&
    other.region == region;

  @override
  int get hashCode =>
    // ignore: unnecessary_parenthesis
    (geonameId == null ? 0 : geonameId!.hashCode) +
    (name.hashCode) +
    (latitude.hashCode) +
    (longitude.hashCode) +
    (timezone.hashCode) +
    (region == null ? 0 : region!.hashCode);

  @override
  String toString() => 'BirthPlace[geonameId=$geonameId, name=$name, latitude=$latitude, longitude=$longitude, timezone=$timezone, region=$region]';

  Map<String, dynamic> toJson() {
    final json = <String, dynamic>{};
    if (this.geonameId != null) {
      json[r'geoname_id'] = this.geonameId;
    } else {
      json[r'geoname_id'] = null;
    }
      json[r'name'] = this.name;
      json[r'latitude'] = this.latitude;
      json[r'longitude'] = this.longitude;
      json[r'timezone'] = this.timezone;
    if (this.region != null) {
      json[r'region'] = this.region;
    } else {
      json[r'region'] = null;
    }
    return json;
  }

  /// Returns a new [BirthPlace] instance and imports its values from
  /// [value] if it's a [Map], null otherwise.
  // ignore: prefer_constructors_over_static_methods
  static BirthPlace? fromJson(dynamic value) {
    if (value is Map) {
      final json = value.cast<String, dynamic>();

      // Ensure that the map contains the required keys.
      // Note 1: the values aren't checked for validity beyond being non-null.
      // Note 2: this code is stripped in release mode!
      assert(() {
        requiredKeys.forEach((key) {
          assert(json.containsKey(key), 'Required key "BirthPlace[$key]" is missing from JSON.');
          assert(json[key] != null, 'Required key "BirthPlace[$key]" has a null value in JSON.');
        });
        return true;
      }());

      return BirthPlace(
        geonameId: mapValueOfType<int>(json, r'geoname_id'),
        name: mapValueOfType<String>(json, r'name')!,
        latitude: num.parse('${json[r'latitude']}'),
        longitude: num.parse('${json[r'longitude']}'),
        timezone: mapValueOfType<String>(json, r'timezone')!,
        region: mapValueOfType<String>(json, r'region'),
      );
    }
    return null;
  }

  static List<BirthPlace> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <BirthPlace>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = BirthPlace.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }

  static Map<String, BirthPlace> mapFromJson(dynamic json) {
    final map = <String, BirthPlace>{};
    if (json is Map && json.isNotEmpty) {
      json = json.cast<String, dynamic>(); // ignore: parameter_assignments
      for (final entry in json.entries) {
        final value = BirthPlace.fromJson(entry.value);
        if (value != null) {
          map[entry.key] = value;
        }
      }
    }
    return map;
  }

  // maps a json object with a list of BirthPlace-objects as value to a dart map
  static Map<String, List<BirthPlace>> mapListFromJson(dynamic json, {bool growable = false,}) {
    final map = <String, List<BirthPlace>>{};
    if (json is Map && json.isNotEmpty) {
      // ignore: parameter_assignments
      json = json.cast<String, dynamic>();
      for (final entry in json.entries) {
        map[entry.key] = BirthPlace.listFromJson(entry.value, growable: growable,);
      }
    }
    return map;
  }

  /// The list of required keys that must be present in a JSON.
  static const requiredKeys = <String>{
    'name',
    'latitude',
    'longitude',
    'timezone',
  };
}

