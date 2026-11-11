//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//
// @dart=2.18

// ignore_for_file: unused_element, unused_import
// ignore_for_file: always_put_required_named_parameters_first
// ignore_for_file: constant_identifier_names
// ignore_for_file: lines_longer_than_80_chars

part of openapi.api;

class LocalizedKoota {
  /// Returns a new [LocalizedKoota] instance.
  LocalizedKoota({
    required this.koota,
    required this.name,
    required this.points,
    required this.maxPoints,
    required this.explanation,
    this.cancellationTexts = const [],
  });

  String koota;

  String name;

  num points;

  num maxPoints;

  String explanation;

  List<String> cancellationTexts;

  @override
  bool operator ==(Object other) => identical(this, other) || other is LocalizedKoota &&
    other.koota == koota &&
    other.name == name &&
    other.points == points &&
    other.maxPoints == maxPoints &&
    other.explanation == explanation &&
    _deepEquality.equals(other.cancellationTexts, cancellationTexts);

  @override
  int get hashCode =>
    // ignore: unnecessary_parenthesis
    (koota.hashCode) +
    (name.hashCode) +
    (points.hashCode) +
    (maxPoints.hashCode) +
    (explanation.hashCode) +
    (cancellationTexts.hashCode);

  @override
  String toString() => 'LocalizedKoota[koota=$koota, name=$name, points=$points, maxPoints=$maxPoints, explanation=$explanation, cancellationTexts=$cancellationTexts]';

  Map<String, dynamic> toJson() {
    final json = <String, dynamic>{};
      json[r'koota'] = this.koota;
      json[r'name'] = this.name;
      json[r'points'] = this.points;
      json[r'max_points'] = this.maxPoints;
      json[r'explanation'] = this.explanation;
      json[r'cancellation_texts'] = this.cancellationTexts;
    return json;
  }

  /// Returns a new [LocalizedKoota] instance and imports its values from
  /// [value] if it's a [Map], null otherwise.
  // ignore: prefer_constructors_over_static_methods
  static LocalizedKoota? fromJson(dynamic value) {
    if (value is Map) {
      final json = value.cast<String, dynamic>();

      // Ensure that the map contains the required keys.
      // Note 1: the values aren't checked for validity beyond being non-null.
      // Note 2: this code is stripped in release mode!
      assert(() {
        requiredKeys.forEach((key) {
          assert(json.containsKey(key), 'Required key "LocalizedKoota[$key]" is missing from JSON.');
          assert(json[key] != null, 'Required key "LocalizedKoota[$key]" has a null value in JSON.');
        });
        return true;
      }());

      return LocalizedKoota(
        koota: mapValueOfType<String>(json, r'koota')!,
        name: mapValueOfType<String>(json, r'name')!,
        points: num.parse('${json[r'points']}'),
        maxPoints: num.parse('${json[r'max_points']}'),
        explanation: mapValueOfType<String>(json, r'explanation')!,
        cancellationTexts: json[r'cancellation_texts'] is Iterable
            ? (json[r'cancellation_texts'] as Iterable).cast<String>().toList(growable: false)
            : const [],
      );
    }
    return null;
  }

  static List<LocalizedKoota> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <LocalizedKoota>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = LocalizedKoota.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }

  static Map<String, LocalizedKoota> mapFromJson(dynamic json) {
    final map = <String, LocalizedKoota>{};
    if (json is Map && json.isNotEmpty) {
      json = json.cast<String, dynamic>(); // ignore: parameter_assignments
      for (final entry in json.entries) {
        final value = LocalizedKoota.fromJson(entry.value);
        if (value != null) {
          map[entry.key] = value;
        }
      }
    }
    return map;
  }

  // maps a json object with a list of LocalizedKoota-objects as value to a dart map
  static Map<String, List<LocalizedKoota>> mapListFromJson(dynamic json, {bool growable = false,}) {
    final map = <String, List<LocalizedKoota>>{};
    if (json is Map && json.isNotEmpty) {
      // ignore: parameter_assignments
      json = json.cast<String, dynamic>();
      for (final entry in json.entries) {
        map[entry.key] = LocalizedKoota.listFromJson(entry.value, growable: growable,);
      }
    }
    return map;
  }

  /// The list of required keys that must be present in a JSON.
  static const requiredKeys = <String>{
    'koota',
    'name',
    'points',
    'max_points',
    'explanation',
    'cancellation_texts',
  };
}

