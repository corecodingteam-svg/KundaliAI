//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//
// @dart=2.18

// ignore_for_file: unused_element, unused_import
// ignore_for_file: always_put_required_named_parameters_first
// ignore_for_file: constant_identifier_names
// ignore_for_file: lines_longer_than_80_chars

part of openapi.api;

class MonthWorking {
  /// Returns a new [MonthWorking] instance.
  MonthWorking({
    required this.month,
    required this.score,
    this.contributions = const {},
    this.dasha = const [],
    required this.jupiterSign,
    required this.saturnSign,
  });

  String month;

  num score;

  Map<String, num> contributions;

  /// Most frequent Maha, Antar, Pratyantar lords
  List<String> dasha;

  int jupiterSign;

  int saturnSign;

  @override
  bool operator ==(Object other) => identical(this, other) || other is MonthWorking &&
    other.month == month &&
    other.score == score &&
    _deepEquality.equals(other.contributions, contributions) &&
    _deepEquality.equals(other.dasha, dasha) &&
    other.jupiterSign == jupiterSign &&
    other.saturnSign == saturnSign;

  @override
  int get hashCode =>
    // ignore: unnecessary_parenthesis
    (month.hashCode) +
    (score.hashCode) +
    (contributions.hashCode) +
    (dasha.hashCode) +
    (jupiterSign.hashCode) +
    (saturnSign.hashCode);

  @override
  String toString() => 'MonthWorking[month=$month, score=$score, contributions=$contributions, dasha=$dasha, jupiterSign=$jupiterSign, saturnSign=$saturnSign]';

  Map<String, dynamic> toJson() {
    final json = <String, dynamic>{};
      json[r'month'] = this.month;
      json[r'score'] = this.score;
      json[r'contributions'] = this.contributions;
      json[r'dasha'] = this.dasha;
      json[r'jupiter_sign'] = this.jupiterSign;
      json[r'saturn_sign'] = this.saturnSign;
    return json;
  }

  /// Returns a new [MonthWorking] instance and imports its values from
  /// [value] if it's a [Map], null otherwise.
  // ignore: prefer_constructors_over_static_methods
  static MonthWorking? fromJson(dynamic value) {
    if (value is Map) {
      final json = value.cast<String, dynamic>();

      // Ensure that the map contains the required keys.
      // Note 1: the values aren't checked for validity beyond being non-null.
      // Note 2: this code is stripped in release mode!
      assert(() {
        requiredKeys.forEach((key) {
          assert(json.containsKey(key), 'Required key "MonthWorking[$key]" is missing from JSON.');
          assert(json[key] != null, 'Required key "MonthWorking[$key]" has a null value in JSON.');
        });
        return true;
      }());

      return MonthWorking(
        month: mapValueOfType<String>(json, r'month')!,
        score: num.parse('${json[r'score']}'),
        contributions: mapCastOfType<String, num>(json, r'contributions')!,
        dasha: json[r'dasha'] is Iterable
            ? (json[r'dasha'] as Iterable).cast<String>().toList(growable: false)
            : const [],
        jupiterSign: mapValueOfType<int>(json, r'jupiter_sign')!,
        saturnSign: mapValueOfType<int>(json, r'saturn_sign')!,
      );
    }
    return null;
  }

  static List<MonthWorking> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <MonthWorking>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = MonthWorking.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }

  static Map<String, MonthWorking> mapFromJson(dynamic json) {
    final map = <String, MonthWorking>{};
    if (json is Map && json.isNotEmpty) {
      json = json.cast<String, dynamic>(); // ignore: parameter_assignments
      for (final entry in json.entries) {
        final value = MonthWorking.fromJson(entry.value);
        if (value != null) {
          map[entry.key] = value;
        }
      }
    }
    return map;
  }

  // maps a json object with a list of MonthWorking-objects as value to a dart map
  static Map<String, List<MonthWorking>> mapListFromJson(dynamic json, {bool growable = false,}) {
    final map = <String, List<MonthWorking>>{};
    if (json is Map && json.isNotEmpty) {
      // ignore: parameter_assignments
      json = json.cast<String, dynamic>();
      for (final entry in json.entries) {
        map[entry.key] = MonthWorking.listFromJson(entry.value, growable: growable,);
      }
    }
    return map;
  }

  /// The list of required keys that must be present in a JSON.
  static const requiredKeys = <String>{
    'month',
    'score',
    'contributions',
    'dasha',
    'jupiter_sign',
    'saturn_sign',
  };
}

