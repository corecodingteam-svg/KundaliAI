//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//
// @dart=2.18

// ignore_for_file: unused_element, unused_import
// ignore_for_file: always_put_required_named_parameters_first
// ignore_for_file: constant_identifier_names
// ignore_for_file: lines_longer_than_80_chars

part of openapi.api;

class LifeAreaSummary {
  /// Returns a new [LifeAreaSummary] instance.
  LifeAreaSummary({
    required this.area,
    required this.name,
    required this.score,
    required this.band,
    required this.text,
  });

  String area;

  String name;

  int score;

  String band;

  String text;

  @override
  bool operator ==(Object other) => identical(this, other) || other is LifeAreaSummary &&
    other.area == area &&
    other.name == name &&
    other.score == score &&
    other.band == band &&
    other.text == text;

  @override
  int get hashCode =>
    // ignore: unnecessary_parenthesis
    (area.hashCode) +
    (name.hashCode) +
    (score.hashCode) +
    (band.hashCode) +
    (text.hashCode);

  @override
  String toString() => 'LifeAreaSummary[area=$area, name=$name, score=$score, band=$band, text=$text]';

  Map<String, dynamic> toJson() {
    final json = <String, dynamic>{};
      json[r'area'] = this.area;
      json[r'name'] = this.name;
      json[r'score'] = this.score;
      json[r'band'] = this.band;
      json[r'text'] = this.text;
    return json;
  }

  /// Returns a new [LifeAreaSummary] instance and imports its values from
  /// [value] if it's a [Map], null otherwise.
  // ignore: prefer_constructors_over_static_methods
  static LifeAreaSummary? fromJson(dynamic value) {
    if (value is Map) {
      final json = value.cast<String, dynamic>();

      // Ensure that the map contains the required keys.
      // Note 1: the values aren't checked for validity beyond being non-null.
      // Note 2: this code is stripped in release mode!
      assert(() {
        requiredKeys.forEach((key) {
          assert(json.containsKey(key), 'Required key "LifeAreaSummary[$key]" is missing from JSON.');
          assert(json[key] != null, 'Required key "LifeAreaSummary[$key]" has a null value in JSON.');
        });
        return true;
      }());

      return LifeAreaSummary(
        area: mapValueOfType<String>(json, r'area')!,
        name: mapValueOfType<String>(json, r'name')!,
        score: mapValueOfType<int>(json, r'score')!,
        band: mapValueOfType<String>(json, r'band')!,
        text: mapValueOfType<String>(json, r'text')!,
      );
    }
    return null;
  }

  static List<LifeAreaSummary> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <LifeAreaSummary>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = LifeAreaSummary.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }

  static Map<String, LifeAreaSummary> mapFromJson(dynamic json) {
    final map = <String, LifeAreaSummary>{};
    if (json is Map && json.isNotEmpty) {
      json = json.cast<String, dynamic>(); // ignore: parameter_assignments
      for (final entry in json.entries) {
        final value = LifeAreaSummary.fromJson(entry.value);
        if (value != null) {
          map[entry.key] = value;
        }
      }
    }
    return map;
  }

  // maps a json object with a list of LifeAreaSummary-objects as value to a dart map
  static Map<String, List<LifeAreaSummary>> mapListFromJson(dynamic json, {bool growable = false,}) {
    final map = <String, List<LifeAreaSummary>>{};
    if (json is Map && json.isNotEmpty) {
      // ignore: parameter_assignments
      json = json.cast<String, dynamic>();
      for (final entry in json.entries) {
        map[entry.key] = LifeAreaSummary.listFromJson(entry.value, growable: growable,);
      }
    }
    return map;
  }

  /// The list of required keys that must be present in a JSON.
  static const requiredKeys = <String>{
    'area',
    'name',
    'score',
    'band',
    'text',
  };
}

