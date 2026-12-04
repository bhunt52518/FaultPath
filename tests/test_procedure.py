from app.models.procedure import TroubleshootingProcedure, ProcedureVersion, DiagnosticStep, DiagnosticTransition





def test_create_procedure_with_steps(db_session):
    procedure = TroubleshootingProcedure(
        title="PVD Motor Fault Diagnosis",
        description="Initial troubleshooting procedure for PVD equipment."
    )

    version = ProcedureVersion(
        troubleshooting_procedure=procedure,
        version_number=1
    )

    step_1 = DiagnosticStep(
        procedure_version=version,
        step_number=1,
        instruction="Verify equipment is in a safe condition.",
        is_safety_critical=True
    )

    step_2 = DiagnosticStep(
        procedure_version=version,
        step_number=2,
        instruction="Inspect the motor connections.",
        is_safety_critical=False
    )

    step_3 = DiagnosticStep(
        procedure_version=version,
        step_number=3,
        instruction="Document the inspection results.",
        is_safety_critical=False
    )

    db_session.add_all([
        procedure,
        version,
        step_1,
        step_2,
        step_3
    ])
    db_session.commit()

    assert procedure.id is not None
    assert version.id is not None

    assert version.procedure_id == procedure.id

    assert len(procedure.versions) == 1
    assert len(version.diagnostic_steps) == 3

    assert step_1.procedure_version_id == version.id
    assert step_2.procedure_version_id == version.id
    assert step_3.procedure_version_id == version.id

    assert step_1.is_safety_critical is True
    assert step_2.is_safety_critical is False

    step_numbers = {
        step.step_number
        for step in version.diagnostic_steps
    }

    assert step_numbers == {1, 2, 3}


def test_diagnostic_step_transitions(db_session):
    procedure = TroubleshootingProcedure(
        title="PVD Motor Diagnostic Workflow",
        description="Test procedure for branching diagnostic steps."
    )

    version = ProcedureVersion(
        troubleshooting_procedure=procedure,
        version_number=1
    )

    step_1 = DiagnosticStep(
        procedure_version=version,
        step_number=1,
        instruction="Evaluate the diagnostic condition.",
        is_safety_critical=True
    )

    step_2 = DiagnosticStep(
        procedure_version=version,
        step_number=2,
        instruction="Continue with the next inspection."
    )

    step_3 = DiagnosticStep(
        procedure_version=version,
        step_number=3,
        instruction="Investigate the alternate fault condition."
    )

    pass_transition = DiagnosticTransition(
        from_step=step_1,
        to_step=step_2,
        outcome="PASS"
    )

    fail_transition = DiagnosticTransition(
        from_step=step_1,
        to_step=step_3,
        outcome="FAIL"
    )

    db_session.add_all([
        procedure,
        version,
        step_1,
        step_2,
        step_3,
        pass_transition,
        fail_transition
    ])
    db_session.commit()

    assert pass_transition.id is not None
    assert fail_transition.id is not None

    assert len(step_1.outgoing_transitions) == 2
    assert len(step_2.incoming_transitions) == 1
    assert len(step_3.incoming_transitions) == 1

    transitions = {
        transition.outcome: transition.to_step.step_number
        for transition in step_1.outgoing_transitions
    }

    assert transitions == {
        "PASS": 2,
        "FAIL": 3
    }

    assert pass_transition.from_step_id == step_1.id
    assert pass_transition.to_step_id == step_2.id

    assert fail_transition.from_step_id == step_1.id
    assert fail_transition.to_step_id == step_3.id
