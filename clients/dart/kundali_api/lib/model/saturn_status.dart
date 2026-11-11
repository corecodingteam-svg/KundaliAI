//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//
// @dart=2.18

// ignore_for_file: unused_element, unused_import
// ignore_for_file: always_put_required_named_parameters_first
// ignore_for_file: constant_identifier_names
// ignore_for_file: lines_longer_than_80_chars

part of openapi.api;

class SaturnStatus {
  /// Returns a new [SaturnStatus] instance.
  SaturnStatus({
    required this.at,
    required this.moonSign,
    required this.sadeSatiActive,
    required this.sadeSatiPhase,
    required this.sadeSati,
    required this.sadeSatiPhasePeriod,
    required this.dhaiyaActive,
    required this.dhaiya,
  });

  DateTime at;

  int moonSign;

  bool sadeSatiActive;

  int? sadeSatiPhase;

  /// Current period, else the next one
  SaturnPhase? sadeSati;

  /// Current phase span, if active
  SaturnPhase? sadeSatiPhasePeriod;

  bool dhaiyaActive;

  /// Current Kantaka/Ashtama period, else the next
  SaturnPhase? dhaiya;

  @override
  bool operator ==(Object other) => identical(this, other) || other is SaturnStatus &&
    other.at == at &&
    other.moonSign == moonSign &&
    other.sadeSatiActive == sadeSatiActive &&
    other.sadeSatiPhase == sadeSatiPhase &&
    other.sadeSati == sadeSati &&
    other.sadeSatiPhasePeriod == sadeSatiPhasePeriod &&
    other.dhaiyaActive == dhaiyaActive &&
    other.dhaiya == dhaiya;

  @override
  int get hashCode =>
    // ignore: unnecessary_parenthesis
    (at.hashCode) +
    (moonSign.hashCode) +
    (sadeSatiActive.hashCode) +
    (sadeSatiPhase == null ? 0 : sadeSatiPhase!.hashCode) +
    (sadeSati == null ? 0 : sadeSati!.hashCode) +
    (sadeSatiPhasePeriod == null ? 0 : sadeSatiPhasePeriod!.hashCode) +
    (dhaiyaActive.hashCode) +
    (dhaiya == null ? 0 : dhaiya!.hashCode);

  @override
  String toString() => 'SaturnStatus[at=$at, moonSign=$moonSign, sadeSatiActive=$sadeSatiActive, sadeSatiPhase=$sadeSatiPhase, sadeSati=$sadeSati, sadeSatiPhasePeriod=$sadeSatiPhasePeriod, dhaiyaActive=$dhaiyaActive, dhaiya=$dhaiya]';

  Map<String, dynamic> toJson() {
    final json = <String, dynamic>{};
      json[r'at'] = this.at.toUtc().toIso8601String();
      json[r'moon_sign'] = this.moonSign;
      json[r'sade_sati_active'] = this.sadeSatiActive;
    if (this.sadeSatiPhase != null) {
      json[r'sade_sati_phase'] = this.sadeSatiPhase;
    } else {
      json[r'sade_sati_phase'] = null;
    }
    if (this.sadeSati != null) {
      json[r'sade_sati'] = this.sadeSati;
    } else {
      json[r'sade_sati'] = null;
    }
    if (this.sadeSatiPhasePeriod != null) {
      json[r'sade_sati_phase_period'] = this.sadeSatiPhasePeriod;
    } else {
      json[r'sade_sati_phase_period'] = null;
    }
      json[r'dhaiya_active'] = this.dhaiyaActive;
    if (this.dhaiya != null) {
      json[r'dhaiya'] = this.dhaiya;
    } else {
      json[r'dhaiya'] = null;
    }
    return json;
  }

  /// Returns a new [SaturnStatus] instance and imports its values from
  /// [value] if it's a [Map], null otherwise.
  // ignore: prefer_constructors_over_static_methods
  static SaturnStatus? fromJson(dynamic value) {
    if (value is Map) {
      final json = value.cast<String, dynamic>();

      // Ensure that the map contains the required keys.
      // Note 1: the values aren't checked for validity beyond being non-null.
      // Note 2: this code is stripped in release mode!
      assert(() {
        requiredKeys.forEach((key) {
          assert(json.containsKey(key), 'Required key "SaturnStatus[$key]" is missing from JSON.');
          assert(json[key] != null, 'Required key "SaturnStatus[$key]" has a null value in JSON.');
        });
        return true;
      }());

      return SaturnStatus(
        at: mapDateTime(json, r'at', r'')!,
        moonSign: mapValueOfType<int>(json, r'moon_sign')!,
        sadeSatiActive: mapValueOfType<bool>(json, r'sade_sati_active')!,
        sadeSatiPhase: mapValueOfType<int>(json, r'sade_sati_phase'),
        sadeSati: SaturnPhase.fromJson(json[r'sade_sati']),
        sadeSatiPhasePeriod: SaturnPhase.fromJson(json[r'sade_sati_phase_period']),
        dhaiyaActive: mapValueOfType<bool>(json, r'dhaiya_active')!,
        dhaiya: SaturnPhase.fromJson(json[r'dhaiya']),
      );
    }
    return null;
  }

  static List<SaturnStatus> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <SaturnStatus>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = SaturnStatus.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }

  static Map<String, SaturnStatus> mapFromJson(dynamic json) {
    final map = <String, SaturnStatus>{};
    if (json is Map && json.isNotEmpty) {
      json = json.cast<String, dynamic>(); // ignore: parameter_assignments
      for (final entry in json.entries) {
        final value = SaturnStatus.fromJson(entry.value);
        if (value != null) {
          map[entry.key] = value;
        }
      }
    }
    return map;
  }

  // maps a json object with a list of SaturnStatus-objects as value to a dart map
  static Map<String, List<SaturnStatus>> mapListFromJson(dynamic json, {bool growable = false,}) {
    final map = <String, List<SaturnStatus>>{};
    if (json is Map && json.isNotEmpty) {
      // ignore: parameter_assignments
      json = json.cast<String, dynamic>();
      for (final entry in json.entries) {
        map[entry.key] = SaturnStatus.listFromJson(entry.value, growable: growable,);
      }
    }
    return map;
  }

  /// The list of required keys that must be present in a JSON.
  static const requiredKeys = <String>{
    'at',
    'moon_sign',
    'sade_sati_active',
    'sade_sati_phase',
    'sade_sati',
    'sade_sati_phase_period',
    'dhaiya_active',
    'dhaiya',
  };
}

