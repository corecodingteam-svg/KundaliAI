//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//
// @dart=2.18

// ignore_for_file: unused_element, unused_import
// ignore_for_file: always_put_required_named_parameters_first
// ignore_for_file: constant_identifier_names
// ignore_for_file: lines_longer_than_80_chars

part of openapi.api;

class SaturnSegment {
  /// Returns a new [SaturnSegment] instance.
  SaturnSegment({
    required this.sign,
    required this.houseFromMoon,
    required this.inside,
    required this.enteredRetrograde,
    required this.start,
    required this.end,
  });

  /// Minimum value: 1
  /// Maximum value: 12
  int sign;

  /// Minimum value: 1
  /// Maximum value: 12
  int houseFromMoon;

  /// False for a gap where Saturn briefly left the period's signs
  bool inside;

  /// Saturn entered this sign while retrograde
  bool enteredRetrograde;

  DateTime start;

  DateTime end;

  @override
  bool operator ==(Object other) => identical(this, other) || other is SaturnSegment &&
    other.sign == sign &&
    other.houseFromMoon == houseFromMoon &&
    other.inside == inside &&
    other.enteredRetrograde == enteredRetrograde &&
    other.start == start &&
    other.end == end;

  @override
  int get hashCode =>
    // ignore: unnecessary_parenthesis
    (sign.hashCode) +
    (houseFromMoon.hashCode) +
    (inside.hashCode) +
    (enteredRetrograde.hashCode) +
    (start.hashCode) +
    (end.hashCode);

  @override
  String toString() => 'SaturnSegment[sign=$sign, houseFromMoon=$houseFromMoon, inside=$inside, enteredRetrograde=$enteredRetrograde, start=$start, end=$end]';

  Map<String, dynamic> toJson() {
    final json = <String, dynamic>{};
      json[r'sign'] = this.sign;
      json[r'house_from_moon'] = this.houseFromMoon;
      json[r'inside'] = this.inside;
      json[r'entered_retrograde'] = this.enteredRetrograde;
      json[r'start'] = this.start.toUtc().toIso8601String();
      json[r'end'] = this.end.toUtc().toIso8601String();
    return json;
  }

  /// Returns a new [SaturnSegment] instance and imports its values from
  /// [value] if it's a [Map], null otherwise.
  // ignore: prefer_constructors_over_static_methods
  static SaturnSegment? fromJson(dynamic value) {
    if (value is Map) {
      final json = value.cast<String, dynamic>();

      // Ensure that the map contains the required keys.
      // Note 1: the values aren't checked for validity beyond being non-null.
      // Note 2: this code is stripped in release mode!
      assert(() {
        requiredKeys.forEach((key) {
          assert(json.containsKey(key), 'Required key "SaturnSegment[$key]" is missing from JSON.');
          assert(json[key] != null, 'Required key "SaturnSegment[$key]" has a null value in JSON.');
        });
        return true;
      }());

      return SaturnSegment(
        sign: mapValueOfType<int>(json, r'sign')!,
        houseFromMoon: mapValueOfType<int>(json, r'house_from_moon')!,
        inside: mapValueOfType<bool>(json, r'inside')!,
        enteredRetrograde: mapValueOfType<bool>(json, r'entered_retrograde')!,
        start: mapDateTime(json, r'start', r'')!,
        end: mapDateTime(json, r'end', r'')!,
      );
    }
    return null;
  }

  static List<SaturnSegment> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <SaturnSegment>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = SaturnSegment.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }

  static Map<String, SaturnSegment> mapFromJson(dynamic json) {
    final map = <String, SaturnSegment>{};
    if (json is Map && json.isNotEmpty) {
      json = json.cast<String, dynamic>(); // ignore: parameter_assignments
      for (final entry in json.entries) {
        final value = SaturnSegment.fromJson(entry.value);
        if (value != null) {
          map[entry.key] = value;
        }
      }
    }
    return map;
  }

  // maps a json object with a list of SaturnSegment-objects as value to a dart map
  static Map<String, List<SaturnSegment>> mapListFromJson(dynamic json, {bool growable = false,}) {
    final map = <String, List<SaturnSegment>>{};
    if (json is Map && json.isNotEmpty) {
      // ignore: parameter_assignments
      json = json.cast<String, dynamic>();
      for (final entry in json.entries) {
        map[entry.key] = SaturnSegment.listFromJson(entry.value, growable: growable,);
      }
    }
    return map;
  }

  /// The list of required keys that must be present in a JSON.
  static const requiredKeys = <String>{
    'sign',
    'house_from_moon',
    'inside',
    'entered_retrograde',
    'start',
    'end',
  };
}

