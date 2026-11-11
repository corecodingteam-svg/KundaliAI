//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//
// @dart=2.18

// ignore_for_file: unused_element, unused_import
// ignore_for_file: always_put_required_named_parameters_first
// ignore_for_file: constant_identifier_names
// ignore_for_file: lines_longer_than_80_chars

part of openapi.api;

class DashaUseOut {
  /// Returns a new [DashaUseOut] instance.
  DashaUseOut({
    required this.maha,
    required this.antar,
    required this.start,
    required this.end,
    required this.mahaScore,
    required this.antarScore,
  });

  String maha;

  String antar;

  DateTime start;

  DateTime end;

  num mahaScore;

  num antarScore;

  @override
  bool operator ==(Object other) => identical(this, other) || other is DashaUseOut &&
    other.maha == maha &&
    other.antar == antar &&
    other.start == start &&
    other.end == end &&
    other.mahaScore == mahaScore &&
    other.antarScore == antarScore;

  @override
  int get hashCode =>
    // ignore: unnecessary_parenthesis
    (maha.hashCode) +
    (antar.hashCode) +
    (start.hashCode) +
    (end.hashCode) +
    (mahaScore.hashCode) +
    (antarScore.hashCode);

  @override
  String toString() => 'DashaUseOut[maha=$maha, antar=$antar, start=$start, end=$end, mahaScore=$mahaScore, antarScore=$antarScore]';

  Map<String, dynamic> toJson() {
    final json = <String, dynamic>{};
      json[r'maha'] = this.maha;
      json[r'antar'] = this.antar;
      json[r'start'] = this.start.toUtc().toIso8601String();
      json[r'end'] = this.end.toUtc().toIso8601String();
      json[r'maha_score'] = this.mahaScore;
      json[r'antar_score'] = this.antarScore;
    return json;
  }

  /// Returns a new [DashaUseOut] instance and imports its values from
  /// [value] if it's a [Map], null otherwise.
  // ignore: prefer_constructors_over_static_methods
  static DashaUseOut? fromJson(dynamic value) {
    if (value is Map) {
      final json = value.cast<String, dynamic>();

      // Ensure that the map contains the required keys.
      // Note 1: the values aren't checked for validity beyond being non-null.
      // Note 2: this code is stripped in release mode!
      assert(() {
        requiredKeys.forEach((key) {
          assert(json.containsKey(key), 'Required key "DashaUseOut[$key]" is missing from JSON.');
          assert(json[key] != null, 'Required key "DashaUseOut[$key]" has a null value in JSON.');
        });
        return true;
      }());

      return DashaUseOut(
        maha: mapValueOfType<String>(json, r'maha')!,
        antar: mapValueOfType<String>(json, r'antar')!,
        start: mapDateTime(json, r'start', r'')!,
        end: mapDateTime(json, r'end', r'')!,
        mahaScore: num.parse('${json[r'maha_score']}'),
        antarScore: num.parse('${json[r'antar_score']}'),
      );
    }
    return null;
  }

  static List<DashaUseOut> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <DashaUseOut>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = DashaUseOut.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }

  static Map<String, DashaUseOut> mapFromJson(dynamic json) {
    final map = <String, DashaUseOut>{};
    if (json is Map && json.isNotEmpty) {
      json = json.cast<String, dynamic>(); // ignore: parameter_assignments
      for (final entry in json.entries) {
        final value = DashaUseOut.fromJson(entry.value);
        if (value != null) {
          map[entry.key] = value;
        }
      }
    }
    return map;
  }

  // maps a json object with a list of DashaUseOut-objects as value to a dart map
  static Map<String, List<DashaUseOut>> mapListFromJson(dynamic json, {bool growable = false,}) {
    final map = <String, List<DashaUseOut>>{};
    if (json is Map && json.isNotEmpty) {
      // ignore: parameter_assignments
      json = json.cast<String, dynamic>();
      for (final entry in json.entries) {
        map[entry.key] = DashaUseOut.listFromJson(entry.value, growable: growable,);
      }
    }
    return map;
  }

  /// The list of required keys that must be present in a JSON.
  static const requiredKeys = <String>{
    'maha',
    'antar',
    'start',
    'end',
    'maha_score',
    'antar_score',
  };
}

