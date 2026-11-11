//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//
// @dart=2.18

// ignore_for_file: unused_element, unused_import
// ignore_for_file: always_put_required_named_parameters_first
// ignore_for_file: constant_identifier_names
// ignore_for_file: lines_longer_than_80_chars

part of openapi.api;

class NatalTransit {
  /// Returns a new [NatalTransit] instance.
  NatalTransit({
    required this.planet,
    required this.longitude,
    required this.sign,
    required this.degreeInSign,
    required this.nakshatra,
    required this.pada,
    required this.speed,
    required this.retrograde,
    required this.houseFromLagna,
    required this.houseFromMoon,
  });

  Planet planet;

  num longitude;

  /// Minimum value: 1
  /// Maximum value: 12
  int sign;

  num degreeInSign;

  /// Minimum value: 1
  /// Maximum value: 27
  int nakshatra;

  /// Minimum value: 1
  /// Maximum value: 4
  int pada;

  num speed;

  bool retrograde;

  /// Minimum value: 1
  /// Maximum value: 12
  int houseFromLagna;

  /// Minimum value: 1
  /// Maximum value: 12
  int houseFromMoon;

  @override
  bool operator ==(Object other) => identical(this, other) || other is NatalTransit &&
    other.planet == planet &&
    other.longitude == longitude &&
    other.sign == sign &&
    other.degreeInSign == degreeInSign &&
    other.nakshatra == nakshatra &&
    other.pada == pada &&
    other.speed == speed &&
    other.retrograde == retrograde &&
    other.houseFromLagna == houseFromLagna &&
    other.houseFromMoon == houseFromMoon;

  @override
  int get hashCode =>
    // ignore: unnecessary_parenthesis
    (planet.hashCode) +
    (longitude.hashCode) +
    (sign.hashCode) +
    (degreeInSign.hashCode) +
    (nakshatra.hashCode) +
    (pada.hashCode) +
    (speed.hashCode) +
    (retrograde.hashCode) +
    (houseFromLagna.hashCode) +
    (houseFromMoon.hashCode);

  @override
  String toString() => 'NatalTransit[planet=$planet, longitude=$longitude, sign=$sign, degreeInSign=$degreeInSign, nakshatra=$nakshatra, pada=$pada, speed=$speed, retrograde=$retrograde, houseFromLagna=$houseFromLagna, houseFromMoon=$houseFromMoon]';

  Map<String, dynamic> toJson() {
    final json = <String, dynamic>{};
      json[r'planet'] = this.planet;
      json[r'longitude'] = this.longitude;
      json[r'sign'] = this.sign;
      json[r'degree_in_sign'] = this.degreeInSign;
      json[r'nakshatra'] = this.nakshatra;
      json[r'pada'] = this.pada;
      json[r'speed'] = this.speed;
      json[r'retrograde'] = this.retrograde;
      json[r'house_from_lagna'] = this.houseFromLagna;
      json[r'house_from_moon'] = this.houseFromMoon;
    return json;
  }

  /// Returns a new [NatalTransit] instance and imports its values from
  /// [value] if it's a [Map], null otherwise.
  // ignore: prefer_constructors_over_static_methods
  static NatalTransit? fromJson(dynamic value) {
    if (value is Map) {
      final json = value.cast<String, dynamic>();

      // Ensure that the map contains the required keys.
      // Note 1: the values aren't checked for validity beyond being non-null.
      // Note 2: this code is stripped in release mode!
      assert(() {
        requiredKeys.forEach((key) {
          assert(json.containsKey(key), 'Required key "NatalTransit[$key]" is missing from JSON.');
          assert(json[key] != null, 'Required key "NatalTransit[$key]" has a null value in JSON.');
        });
        return true;
      }());

      return NatalTransit(
        planet: Planet.fromJson(json[r'planet'])!,
        longitude: num.parse('${json[r'longitude']}'),
        sign: mapValueOfType<int>(json, r'sign')!,
        degreeInSign: num.parse('${json[r'degree_in_sign']}'),
        nakshatra: mapValueOfType<int>(json, r'nakshatra')!,
        pada: mapValueOfType<int>(json, r'pada')!,
        speed: num.parse('${json[r'speed']}'),
        retrograde: mapValueOfType<bool>(json, r'retrograde')!,
        houseFromLagna: mapValueOfType<int>(json, r'house_from_lagna')!,
        houseFromMoon: mapValueOfType<int>(json, r'house_from_moon')!,
      );
    }
    return null;
  }

  static List<NatalTransit> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <NatalTransit>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = NatalTransit.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }

  static Map<String, NatalTransit> mapFromJson(dynamic json) {
    final map = <String, NatalTransit>{};
    if (json is Map && json.isNotEmpty) {
      json = json.cast<String, dynamic>(); // ignore: parameter_assignments
      for (final entry in json.entries) {
        final value = NatalTransit.fromJson(entry.value);
        if (value != null) {
          map[entry.key] = value;
        }
      }
    }
    return map;
  }

  // maps a json object with a list of NatalTransit-objects as value to a dart map
  static Map<String, List<NatalTransit>> mapListFromJson(dynamic json, {bool growable = false,}) {
    final map = <String, List<NatalTransit>>{};
    if (json is Map && json.isNotEmpty) {
      // ignore: parameter_assignments
      json = json.cast<String, dynamic>();
      for (final entry in json.entries) {
        map[entry.key] = NatalTransit.listFromJson(entry.value, growable: growable,);
      }
    }
    return map;
  }

  /// The list of required keys that must be present in a JSON.
  static const requiredKeys = <String>{
    'planet',
    'longitude',
    'sign',
    'degree_in_sign',
    'nakshatra',
    'pada',
    'speed',
    'retrograde',
    'house_from_lagna',
    'house_from_moon',
  };
}

