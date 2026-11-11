//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//
// @dart=2.18

// ignore_for_file: unused_element, unused_import
// ignore_for_file: always_put_required_named_parameters_first
// ignore_for_file: constant_identifier_names
// ignore_for_file: lines_longer_than_80_chars

part of openapi.api;

class Working {
  /// Returns a new [Working] instance.
  Working({
    this.karakas = const [],
    this.significators = const [],
    this.afflictions = const [],
    this.dashaPeriods = const [],
    this.doubleTransitMonths = const [],
    this.windows = const [],
    this.factorWeights = const {},
  });

  List<String> karakas;

  List<SignificatorOut> significators;

  List<AfflictionOut> afflictions;

  List<DashaUseOut> dashaPeriods;

  List<DoubleTransitOut> doubleTransitMonths;

  List<WindowWorking> windows;

  Map<String, num> factorWeights;

  @override
  bool operator ==(Object other) => identical(this, other) || other is Working &&
    _deepEquality.equals(other.karakas, karakas) &&
    _deepEquality.equals(other.significators, significators) &&
    _deepEquality.equals(other.afflictions, afflictions) &&
    _deepEquality.equals(other.dashaPeriods, dashaPeriods) &&
    _deepEquality.equals(other.doubleTransitMonths, doubleTransitMonths) &&
    _deepEquality.equals(other.windows, windows) &&
    _deepEquality.equals(other.factorWeights, factorWeights);

  @override
  int get hashCode =>
    // ignore: unnecessary_parenthesis
    (karakas.hashCode) +
    (significators.hashCode) +
    (afflictions.hashCode) +
    (dashaPeriods.hashCode) +
    (doubleTransitMonths.hashCode) +
    (windows.hashCode) +
    (factorWeights.hashCode);

  @override
  String toString() => 'Working[karakas=$karakas, significators=$significators, afflictions=$afflictions, dashaPeriods=$dashaPeriods, doubleTransitMonths=$doubleTransitMonths, windows=$windows, factorWeights=$factorWeights]';

  Map<String, dynamic> toJson() {
    final json = <String, dynamic>{};
      json[r'karakas'] = this.karakas;
      json[r'significators'] = this.significators;
      json[r'afflictions'] = this.afflictions;
      json[r'dasha_periods'] = this.dashaPeriods;
      json[r'double_transit_months'] = this.doubleTransitMonths;
      json[r'windows'] = this.windows;
      json[r'factor_weights'] = this.factorWeights;
    return json;
  }

  /// Returns a new [Working] instance and imports its values from
  /// [value] if it's a [Map], null otherwise.
  // ignore: prefer_constructors_over_static_methods
  static Working? fromJson(dynamic value) {
    if (value is Map) {
      final json = value.cast<String, dynamic>();

      // Ensure that the map contains the required keys.
      // Note 1: the values aren't checked for validity beyond being non-null.
      // Note 2: this code is stripped in release mode!
      assert(() {
        requiredKeys.forEach((key) {
          assert(json.containsKey(key), 'Required key "Working[$key]" is missing from JSON.');
          assert(json[key] != null, 'Required key "Working[$key]" has a null value in JSON.');
        });
        return true;
      }());

      return Working(
        karakas: json[r'karakas'] is Iterable
            ? (json[r'karakas'] as Iterable).cast<String>().toList(growable: false)
            : const [],
        significators: SignificatorOut.listFromJson(json[r'significators']),
        afflictions: AfflictionOut.listFromJson(json[r'afflictions']),
        dashaPeriods: DashaUseOut.listFromJson(json[r'dasha_periods']),
        doubleTransitMonths: DoubleTransitOut.listFromJson(json[r'double_transit_months']),
        windows: WindowWorking.listFromJson(json[r'windows']),
        factorWeights: mapCastOfType<String, num>(json, r'factor_weights')!,
      );
    }
    return null;
  }

  static List<Working> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <Working>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = Working.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }

  static Map<String, Working> mapFromJson(dynamic json) {
    final map = <String, Working>{};
    if (json is Map && json.isNotEmpty) {
      json = json.cast<String, dynamic>(); // ignore: parameter_assignments
      for (final entry in json.entries) {
        final value = Working.fromJson(entry.value);
        if (value != null) {
          map[entry.key] = value;
        }
      }
    }
    return map;
  }

  // maps a json object with a list of Working-objects as value to a dart map
  static Map<String, List<Working>> mapListFromJson(dynamic json, {bool growable = false,}) {
    final map = <String, List<Working>>{};
    if (json is Map && json.isNotEmpty) {
      // ignore: parameter_assignments
      json = json.cast<String, dynamic>();
      for (final entry in json.entries) {
        map[entry.key] = Working.listFromJson(entry.value, growable: growable,);
      }
    }
    return map;
  }

  /// The list of required keys that must be present in a JSON.
  static const requiredKeys = <String>{
    'karakas',
    'significators',
    'afflictions',
    'dasha_periods',
    'double_transit_months',
    'windows',
    'factor_weights',
  };
}

